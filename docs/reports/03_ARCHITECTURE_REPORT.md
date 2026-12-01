---
title: "Pension Management System — Architecture Report"
subtitle: "SWE4040 A · Software Construction and Development"
---

# 1. Architectural overview

The PMS is a classic **three-tier** system communicating over a versioned REST API (`/api/v1`).

```
 Browser (React 18 + TypeScript SPA)
        |  HTTPS, JSON, Bearer JWT
        v
 nginx  --- serves the built SPA, proxies /api/ --->  Flask API (gunicorn)
                                                         |
                                  resources -> services -> models
                                                         |
                                                  SQLAlchemy ORM
                                                         |
                                                 SQLite database file
```

| Tier | Technology | Responsibility |
|---|---|---|
| Presentation | React, TypeScript, Vite, Tailwind, React Router, Chart.js, Axios | Screens, role-aware navigation, forms, charts, accessibility settings |
| Application | Python 3.12, Flask 3, Flask-RESTX, PyJWT, ReportLab, openpyxl | Authentication, authorisation, business rules, reporting, assistant |
| Data | SQLite, SQLAlchemy, Flask-Migrate (Alembic) | Persistence, constraints, migrations |

# 2. Back-end structure

```
backend/app/
  __init__.py     application factory, namespace registration, security headers
  config.py       environment-driven settings; constants.py single-source constants
  auth/           token creation/validation, permission matrix, route decorators
  resources/      HTTP layer: parse input, check permission, call a service, shape output
  services/       business logic (pure rules separated from database access)
  models/         SQLAlchemy models (18 tables)
  cli.py          `flask seed` (roles, rules, demo users, relative-date history)
backend/migrations/   three Alembic revisions
backend/tests/        13 test modules
```

**Layering rule:** resources contain no business logic; services contain no HTTP concerns; pure modules (`pension_calculator`, `benefit_rules`, `interest_calc`, `rule_validation`, `member_validation`) perform no I/O and are tested against hand-calculated values. This is the main reason the financial code is easy to verify.

## 2.1 API namespaces

| Path | Purpose |
|---|---|
| `/auth` | login, me, change-password, logout, refresh |
| `/users` | administrator user management |
| `/members`, `/employers` | records; member account, transactions, contributions, missing periods |
| `/contributions` | record, list, verify, reject, missing |
| `/calculator` | project, history |
| `/benefits` | beneficiaries, claims, approve, reject |
| `/interest` | preview and credit monthly interest |
| `/rules` | read and update pension rules |
| `/reports` | six report types as JSON, PDF or Excel |
| `/dashboard` | role-specific live figures |
| `/audit-logs` | read-only audit trail and action list |
| `/ai` | chat and conversation history |
| `/health` | liveness check |

Interactive documentation is served at `/api/v1/docs`.

# 3. Data architecture

18 tables: `users`, `roles`, `user_roles`, `revoked_tokens`, `employers`, `members`, `pension_accounts`, `contributions`, `transactions`, `beneficiaries`, `benefit_claims`, `benefit_payouts`, `pension_rules`, `pension_calculations`, `reports`, `audit_logs`, `ai_conversations`, `ai_messages`.

```
users 1--* user_roles *--1 roles
users 1--0..1 members *--0..1 employers
members 1--1 pension_accounts 1--* contributions 1--* transactions
members 1--* beneficiaries ; pension_accounts 1--* benefit_claims 1--* benefit_payouts
users 1--* audit_logs, reports, ai_conversations 1--* ai_messages
```

## 3.1 Integrity guarantees enforced by the database

| Guarantee | Mechanism |
|---|---|
| One contribution per account and period | `UNIQUE(account_id, period_start, period_end)` |
| A contribution can post to the ledger only once per source | `UNIQUE(contribution_id, source)` on `transactions` |
| Non-negative contribution amounts | `CHECK >= 0` |
| One pension account per member | `UNIQUE(member_id)` |
| No duplicate identities | unique email, national ID, membership number, account number |
| Money precision | `Numeric`/`Decimal`; exact decimal strings in the API |

## 3.2 The ledger

`transactions` is append-only and holds signed amounts. **Balance = SUM(transactions.amount)** and is never stored, so it cannot drift. A contribution is posted to the ledger only when verified, and the verify step runs inside one database transaction. Benefit payouts and interest are also ledger entries.

# 4. Security architecture

| Layer | Control |
|---|---|
| Identity | Werkzeug password hashing; account lock after 5 failures for 15 minutes; per-IP login rate limit returning 429 with Retry-After |
| Sessions | JWT (HS256) with `jti`; `revoked_tokens` table; logout and refresh revoke the old token; short expiry |
| Authorisation | Single permission matrix (`auth/permissions.py`) applied by decorators on every route; object-level check so members reach only their own records |
| Password policy | Forced change for admin-created users and admin resets, enforced on all protected routes |
| Transport and browser | Security headers (nosniff, frame deny, no-referrer, no-store); CORS restricted to configured origins |
| Secrets | Environment variables only; production start-up refuses default secrets; seeding in production requires an explicit password |
| Accountability | `audit_logs` records actor, action, entity, details and IP for sensitive operations |
| Assistant | Read-only, no tools, cannot change balances; account data limited to the signed-in member; questions about others are refused |

# 5. Front-end architecture

```
frontend/src/
  api/client.ts       Axios instance, token header, error extraction, 401 handling
  store/              AuthContext (session, roles), AccessibilityContext
  layouts/            AppShell, Topbar, MenuDrawer, navConfig (per-role navigation)
  components/         ProtectedRoute, KpiCard, TrendChart, ui/ primitives, motion/
  pages/              admin/, officer/, auditor/, member/, shared/, Login, LandingPage
  lib/format.ts       currency (configurable) and date formatting
  types/api.ts        typed API contracts
```

* **Routing and guards:** `ProtectedRoute` checks authentication and role, and redirects users who must change their password.
* **Single sources of truth:** navigation in `navConfig.ts`, API types in `types/api.ts`, currency in `lib/format.ts`, design tokens in `index.css` and `tailwind.config.ts`.
* **Configuration:** `VITE_API_BASE_URL`, `VITE_API_PROXY_TARGET`, `VITE_CURRENCY`, `VITE_FOOTER_NOTE` (all optional).
* **Accessibility:** text size, high-contrast and reduced-motion settings stored per browser and applied as attributes on the root element.

# 6. AI assistant architecture

```
message -> classify (general | account | projection | navigation)
        -> build context (only the signed-in member's own data, if account)
        -> provider? --yes--> external LLM via provider interface
                     --no / error--> rule-based fallback (about 35-topic knowledge base)
        -> store conversation -> answer
```

The provider layer is an interface (`Provider.complete`), so another model can be added by subclassing. The default `fallback` mode needs no key and no network. Input is length-limited and requests to change data are classified as general and politely refused.

# 7. Deployment architecture

* `docker compose up --build` starts two containers: the Flask API under gunicorn (runs migrations and seeds once at start) and nginx serving the built SPA and proxying `/api/`.
* The SQLite file lives on the `pms-data` volume; backup is a file copy.
* CI (GitHub Actions) runs tests with an 80% coverage gate, applies migrations to a fresh database, type-checks and builds the front end, and audits dependencies.

# 8. Quality attributes and trade-offs

| Attribute | Approach | Trade-off |
|---|---|---|
| Correctness | Decimal maths, constraints, derived balances | Balance reads require a SUM (fine at this scale) |
| Security | Server-side checks, revocation, audit | In-memory rate limiter limits horizontal scaling |
| Maintainability | Layering, pure modules, migrations | More files than a monolithic script |
| Portability | SQLite, Docker | One writer at a time; not for high concurrency |
| Extensibility | Rules table, provider interface, permission matrix | Rule ranges must be validated carefully |

# 9. Known architectural limitations

Single-server rate limiting; SQLite concurrency; lump-sum-only benefit model; no email service; no stored report history. Each is documented in `docs/KNOWN_GAPS.md` and has a clear upgrade path (shared cache for rate limiting, PostgreSQL or MySQL behind the same SQLAlchemy models, additional claim types, an email provider).
