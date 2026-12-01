---
title: "Pension Management System — Quality, Testing and Security Report"
subtitle: "SWE4040 A · Software Construction and Development"
---

# 1. Purpose and evidence levels

This report states what has been checked and how strongly. Each claim is tagged:

* **Executed (developer machine):** run by the team on a machine with dependencies installed.
* **Executed (sandbox):** run in an offline environment (compilation only).
* **Not yet executed:** written or implemented but not yet run.

# 2. Test strategy

| Level | Scope | Tooling |
|---|---|---|
| Unit (pure logic) | Pension calculator, benefit eligibility and allocation, interest, validators, tokens, permissions, assistant classifier | pytest / unittest |
| API | Authentication, members, contributions, benefits, interest, reporting, assistant, security | pytest with Flask test client |
| Security | Lock-out, rate limit, token revocation, forced password change, cross-account access | `test_security.py`, `test_api_auth.py` |
| Financial | Known inputs against independently computed outputs; rounding; edge cases (zero rate, zero balance) | `test_pension_calculator.py`, `test_benefits_core.py` |
| Manual | Role-by-role click-through | `docs/TEST_PLAN.md` |
| Continuous integration | Tests with 80% coverage gate, fresh-database migration, front-end type check and build, `npm audit` | `.github/workflows/ci.yml` |

# 3. Current evidence

| Item | Status |
|---|---|
| Back-end suite (13 modules) | Executed (developer machine): 154 passing in an earlier run. Modules added or changed since (security, benefits, interest, seed window) are **not yet executed** |
| Python compilation of all application code after the final clean-up | Executed (sandbox) |
| `flask db upgrade` on a fresh database | Not yet executed after the latest migrations |
| `npm run typecheck` and `npm run build` after the final clean-up | Not yet executed |
| `npm audit` | Previously reported 4 vulnerabilities (3 moderate, 1 high); not yet resolved |
| Manual role test plan | Not yet executed |
| Coverage against 80% target | Gated in CI; not yet measured |
| AI provider against a live model | Not tested (fake HTTP layer only) |

**No result in this report should be presented as passing unless the checklist below has been run.**

# 4. Pre-presentation verification checklist

Run in this order; stop and fix at the first failure.

```
cd backend
python -m venv .venv && .venv\Scripts\activate        (Linux/macOS: source .venv/bin/activate)
pip install -r requirements-dev.txt
pytest --cov=app --cov-report=term-missing
set DATABASE_URL=sqlite:///fresh.db && flask --app run db upgrade     (use export on Linux/macOS)

cd ..\frontend
npm ci
npm run typecheck
npm run build
npm audit --audit-level=high

cd ..
reset_database.bat            (re-seed with current relative-date history)
```

Then complete `docs/TEST_PLAN.md` once for each of the four roles. Record the date, the pass count and any failures in `PROJECT_STATUS.md`.

# 5. Code quality actions taken

| Action | Effect |
|---|---|
| Single source of truth for rates (seed reads the rules table), currency (`constants.py`, `lib/format.ts`), navigation and API types | Changing a value in one place changes it everywhere |
| Removal of invented figures and demo-only wording from the UI, PDFs and assistant | Interface shows only real data |
| Configurable currency, API proxy target and footer text | No literals tied to one environment |
| Seed history generated relative to today | Statements and interest always have real history; no stale dates |
| Removal of unused dependencies (MySQL driver, cryptography) and of dead scripts and components | Smaller image, fewer vulnerabilities to track |
| Pure, I/O-free calculation modules | Financial logic verifiable by hand |
| LF line endings, `.editorconfig`, `.gitignore` | Clean diffs across the team's operating systems |

# 6. Security assessment

| Risk | Control | Verified by |
|---|---|---|
| Credential guessing | 5-strike lock, per-IP limit, hashing | `test_api_auth.py`, `test_security.py` (not yet re-run) |
| Stolen or stale token | Expiry, `jti` revocation, logout and refresh revoke | `test_security.py` |
| Privilege escalation | Server-side permission matrix, object-level member check | `test_auth_core.py`, API tests |
| Cross-account data leak | Members limited to own records; assistant uses only own data | `test_api_members.py`; assistant question classification in `test_ai.py`. A dedicated assistant cross-account API test should be added |
| Duplicate financial postings | Database uniqueness constraints; transactional verify | `test_contributions.py` |
| Balance tampering | Ledger append-only; balance derived; AI has no write path | Design (application code has no update or delete path for transactions; the seed command only back-dates posting time); `test_contributions.py` for derived balance |
| Secret exposure | Environment variables; production start-up guard; seed guard | Code review |
| Browser attacks | Security headers; CORS allow-list | Code review |
| Untracked changes | Audit log on sensitive actions | API tests that check audit entries (e.g. `test_api_members.py`, `test_api_benefits.py`) |

**Residual risks:** in-memory rate limiter (single host only); no email-based recovery; dependency vulnerabilities pending `npm audit fix`; no penetration test.

# 7. Financial correctness

* All money is `Decimal` with 28-digit intermediate precision and half-up rounding to cents only at the end.
* API money values are exact decimal strings; the interface converts to a number only for display.
* Death-claim shares must total exactly 100% and the balance is split to the cent so that no cent is created or lost.
* Interest is credited once per account and month, from completed months only.

# 8. Recommended improvements after presentation

1. Add front-end component tests and one end-to-end scenario (record, verify, statement).
2. Replace the in-memory rate limiter with a shared store.
3. Add an email provider for password recovery.
4. Evaluate a client-server database before any multi-user production use.
5. Test the optional AI provider against a live model with spend limits.
