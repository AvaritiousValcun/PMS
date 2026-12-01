# Project Status

**Current phase:** Backend feature-complete in code (Phases 1-5). **Frontend is now fully wired —
every nav item on every role routes to a real, API-backed screen; there are no remaining
`ComingSoon` placeholders.** Next: run the backend test suite and `npm run dev` against it on a
machine with network access (this sandbox has none — see Session 3/4 below) and click through.
*Last updated: 1 Dec 2026 (Session 10)*

## Session 10: presentation and deployment readiness
- **Changed:** currency, API proxy target and landing footer are config (`VITE_CURRENCY`, `VITE_API_PROXY_TARGET`, `VITE_FOOTER_NOTE`, see `frontend/.env.example`); `formatKES` renamed `formatMoney` (one `CURRENCY` constant); unused PyMySQL/cryptography removed from `requirements.txt`; pytest moved to `requirements-dev.txt`; `flask seed` in production requires `SEED_DEMO_PASSWORD`; empty dirs removed; Vite no longer auto-opens a browser.
- **Docs:** `docs/reports/` holds the project, progress, architecture, quality/testing/security reports and the presentation guide (Markdown source and Word exports).
- **Verified here:** `compileall` of the backend only. **Not run (no network or dependencies):** pytest, `flask db upgrade`, `npm run typecheck`, `npm run build`, `npm audit`, manual test plan. Checklist: `docs/reports/04_QUALITY_TESTING_SECURITY_REPORT.md` section 4.
- **Next:** run that checklist, fix any failure, then deploy with Docker Compose.

## Session 9: benefit exit, beneficiaries, interest, relative seed
- **Backend:** models `Beneficiary`, `BenefitClaim`, `BenefitPayout` (migration `b7d2e41c9a55`); services `benefit_rules.py` / `interest_calc.py` (pure) and `benefits.py` / `interest.py` (DB); APIs under `/benefits` and `/interest` (see API_DOCUMENTATION.md). New permissions: `benefits:read|request|approve`, `beneficiaries:write`, `self:beneficiaries`, `interest:post`. New rule `annual_interest_rate`. Assumptions are listed in `docs/KNOWN_GAPS.md`.
- **Frontend:** Member > Beneficiaries; Officer > Claims (request); Admin > Claims (approve/reject) and Interest (preview/credit); Auditor > Claims (read-only).
- **Seed:** history is now relative to today (10 months ending two months back; last month left to record) and ledger rows are posted on the contribution date, so statements and interest have real history. Tests derive their periods from `seed_window()` instead of fixed 2026 dates.
- **Verified here:** `py_compile` of everything; 31 pure unit tests (`test_benefits_core.py`, `SeedWindowTests`, `test_phase3_core.py`) executed. **Not run (no Flask/SQLAlchemy/network in the sandbox):** `pytest` (incl. new `tests/test_api_benefits.py`), `flask db upgrade`, `npm run typecheck`, `npm run build`.
- **Action needed:** `reset_database.bat`, then `python -m pytest`, `npm run typecheck`, `npm run build`; report any failure.

## Session 8: quality pass (no behaviour changes to business rules)
- **Removed made-up numbers:** landing-page hero no longer shows fabricated KES balances (now an unnumbered ledger-flow card). Seed members now "join" on the first day of the seeded history, so a member no longer shows 98 phantom missing periods; the profile's missing-periods note is a short summary (first 12 + count).
- **Single sources of truth:** contribution rates in the seed come from the seeded `RULES`; currency in `app/constants.py`; lock-out limits are config (`LOGIN_MAX_FAILED`, `LOGIN_LOCK_MINUTES`); month ends via `calendar`.
- **Production guard:** `PMS_ENV=production` refuses to start with default secrets; `docker-compose.yml` now requires real secrets and forces a password change for seeded users.
- **Wording:** removed "academic demonstration/synthetic" text from PDFs, assistant prompt and rule descriptions; landing footer shortened.
- **Repo hygiene:** deleted dead `serve_preview.py` (pointed at a file that did not exist) and unused `ComingSoon`; LF line endings everywhere (`.gitattributes`, `.editorconfig`); proper `.gitignore`; favicon and meta tags; `start_backend.bat` and `reset_database.bat`.
- **Action needed:** run `reset_database.bat` once so your existing database picks up the new seed.

## Session 7: assistant fix (no API key needed)
- **Bug found from your member recording:** "what is my *current* balance" was classified as general because the account pattern only matched `my balance` with nothing between the words; "how much is it" had no context at all.
- **Fix:** `classify.py` rewritten (flexible personal-balance phrasing, follow-ups inherit the previous question's topic via conversation history, questions about other people or requests to change things are classified general so no account data is used). `fallback.py` now has a ~35-topic hand-written knowledge base (contribution types, verification/pending, ledger, retirement age, annuity/lump sum, DC vs DB, vesting, withdrawals/exit, beneficiaries, returns, risk, fees, tax, inflation, calculator, statements, privacy, scams, roles, planning tips), etiquette (greetings, thanks, goodbye, apology, rude input, who-are-you), polite refusals (investment advice, moving money, other members' data) and page-specific navigation help using the real nav labels. Account answers adapt to the question (pending, employer/employee split, latest contributions).
- **Tests:** `AssistantBehaviourTests` added to `tests/test_ai.py`; the whole AI unit file (27 tests) passes in the sandbox. API-level tests not re-run here: run `pytest`.

## Session 6: security hardening, delivery files (offline sandbox)
- **Database decision: SQLite stays.** Docs, `.env.example`, schema and context updated; MySQL is no longer a target.
- **Backend:** per-IP login rate limit (429 + Retry-After); JWT `jti` + `revoked_tokens` table; `POST /auth/logout` and `/auth/refresh`; `users.must_change_password` (set for admin-created users and admin password resets, enforced on all permission-protected routes, cleared by change-password; optional for seed via `SEED_FORCE_PASSWORD_CHANGE=1`); admin `PATCH /users/{id}` accepts `password`; security response headers. Migration `a1f3c9d27b10`. Tests: `tests/test_security.py`.
- **Frontend:** `ChangePasswordPage` (`/change-password`, forced redirect via `ProtectedRoute`), drawer link, logout now revokes the token server-side.
- **Delivery:** `README.md`, `docker-compose.yml` + Dockerfiles + nginx, `.github/workflows/ci.yml` (coverage >= 80%, migration check, build, npm audit), `docs/DEPLOYMENT.md`, `docs/TEST_PLAN.md`, `docs/KNOWN_GAPS.md`.
- **Verified here:** `py_compile` of all touched Python only. **Not run:** pytest, flask db upgrade, tsc, vite (no network/deps). Run `pytest`, `flask db upgrade`, `npm run typecheck` first and report failures.

## Session 5: motion + 3D layer (frontend visual pass)
- **No new dependencies.** CSS 3D + small hooks only. Reference: the two screen recordings (teal-slate, volt accent, edge MENU tab, door drawer, accessibility panel).
- **New:** `components/motion/` — `LedgerStack` (3D plate-per-year stack: drops in once, follows pointer + scroll, compresses while signing in), `Tilt`, `SlidingTabs`, `CountUp`, `RouteStage` (3D flap lifts when crossing landing → login → portal). `store/AccessibilityContext.tsx` (text size, high contrast, reduce motion; persisted, applied as `data-*` on `<html>`). `layouts/MenuDrawer.tsx` (edge MENU tab, door-open drawer, page behind tilts back).
- **Rewritten:** `LandingPage` (hero stack, role tabs, "how a balance gets made" line that draws once), `Login` (show/hide password, busy bar, alert shake, stack seals on submit), `Topbar` (sliding nav highlight that survives per-page remounts; dead Help/Bell buttons and the seconds clock removed).
- **Touched:** `index.css` (motion layer appended; old flat `page-enter` replaced by a 3D settle + short child stagger), `Button` (press feedback; `accent` gets a light sweep), `KpiCard` (figures count up), `ReportsPage` (report type now `SlidingTabs`), `AppShell` (clears the MENU tab), `App.tsx`/`main.tsx` (providers).
- **Verified here:** syntax-only `tsc` pass over all `src` (no parse errors); the 3D stack CSS rendered in headless Chromium and inspected. **Not verified:** `npm run dev`/`build`, full `tsc -b`, and a live click-through (no `node_modules`/network in this sandbox). Run `npm run typecheck && npm run dev` and click through each role.
- **Sign-up:** intentionally not added. Accounts are admin-provisioned (backend has no self-registration); the login screen says so.

## Session 4: Employers (the last placeholder), closed out
- `pages/officer/EmployersPage.tsx` — `GET/POST /employers` + `PATCH /employers/{id}`: search,
  create form, inline edit (name, registration no., contact, address), activate/deactivate.
  Mounted at `/officer/employers` only.
- **Found and fixed a latent bug, not just a missing page:** `/admin/employers` was routed and in
  `navConfig.ts`, but `auth/permissions.py` never grants `admin` the `employers:read`/`write`
  permissions (only `officer` has them) — that link would have 403'd for every admin, same class
  of bug as the admin/contributions one fixed in Session 2. Removed the `/admin/employers` route
  and its nav entry rather than building a page nothing can reach; employer data is still visible
  to admins indirectly via each member's `employer_name` on `/admin/members`.
- Removed the now-fully-unused `ComingSoon` import from `App.tsx` (every route maps to a real
  component as of this session; the component file itself is left in place in case a future
  module needs a placeholder again).
- **Verified here:** `tsc -b --noEmit` across the whole frontend — clean, zero errors (previous
  session's pre-existing `TS5101 baseUrl` warning no longer appears either, now that the build
  cache has turned over). Brace/paren balance check on the new file. **Not verified:** `vite
  build`/`npm run dev` and a live click-through — same sandbox limitation as Session 3 (no
  network, and the bundled `node_modules`' native `rollup` binary is Windows-built).

## Session 3: remaining frontend modules built, type-checked
- **Still no network in this sandbox** (`pip install`, `npm install` both fail — confirmed again
  this session). Unlike Session 2, `frontend/node_modules` and `backend/.venv` are now present in
  the uploaded project, but `.venv` is a Windows venv (`Scripts/python.exe`, a Windows PE binary)
  and cannot run on this Linux container, so the backend still could not be exercised here.
  `node_modules` largely works (pure JS), **except** the bundled `rollup`/`esbuild` native
  binaries are platform-specific: `npx tsc -b --noEmit` runs fine, but `vite build` fails here with
  `Cannot find module @rollup/rollup-linux-x64-gnu` (an optional-dependency/platform mismatch, not
  a code defect — your Windows `npm run dev` in the CMD history used the same `node_modules`
  successfully). **Run `npm run dev` / `npm run build` on your machine to confirm the production
  bundle; `tsc -b --noEmit` is the only check this sandbox could actually run, and it passed clean**
  (no new errors from anything below; the single pre-existing `TS5101 baseUrl deprecated` warning
  in `tsconfig.json` is unrelated and was already there).
- **Built, wired into `App.tsx`, and type-checked:**
  - `pages/shared/CalculatorPage.tsx` — `POST /calculator/project` + `GET /calculator/history`;
    member search for officers (`canChooseMember`), self-only for members; optional overrides,
    save-to-history checkbox, results KPIs, year-by-year schedule table, plain-English explanation
    and disclaimer. Mounted at `/officer/calculator` and `/member/calculator`.
  - `pages/shared/ReportsPage.tsx` — type picker (staff types for officer/auditor, personal
    `statement`/`projection` for members), date/period filters, `GET /reports/{type}?format=json`
    rendered as a generic column/row table, plus PDF/Excel download buttons that fetch the same
    endpoint with the stored bearer token and trigger a browser download. Mounted at
    `/officer/reports`, `/auditor/reports`, `/member/reports`.
  - `pages/admin/RulesPage.tsx` — lists the 6 rules from `GET /rules` with their allowed range,
    inline edit + `PATCH /rules/{key}`. Mounted at `/admin/rules`.
  - `pages/admin/UsersPage.tsx` — `GET/POST /users`, inline role change and activate/disable via
    `PATCH /users/{id}`; blocks self-demotion/self-disable in the UI (backend already enforces it).
    Mounted at `/admin/users`.
  - `pages/shared/AuditLogsPage.tsx` — action/entity-type filters from `GET /audit-logs` +
    `/audit-logs/actions`, paginated table, expandable JSON details per row. Mounted at
    `/admin/audit-logs` and `/auditor/audit-logs`.
  - `pages/member/AssistantPage.tsx` — chat UI for `POST /ai/chat`, carries `session_id` across
    turns, shows each reply's `label` (e.g. "Simulated estimate"), 1000-char input cap matching the
    backend limit. Mounted at `/member/assistant`.
  - `pages/member/MemberContributionsPage.tsx` — a member's own contribution history via
    `GET /members/{id}/contributions` (members have no `contributions:read`, only `self:read`, so
    this deliberately does not reuse the officer `/contributions` list). Mounted at
    `/member/contributions`.
  - `pages/auditor/AuditorContributionsPage.tsx` — read-only `GET /contributions` list (filters,
    no verify/reject actions, since auditors have `contributions:read` but not
    `contributions:verify`). Mounted at `/auditor/contributions`.
  - `pages/shared/MemberProfile.tsx` extended with optional `memberId`/`backLabel` props (falls
    back to the existing `:id` route param) so it can be reused read-only for a member viewing
    their own profile; `pages/member/MyProfile.tsx` is the thin wrapper that passes the logged-in
    user's own `member_id`. Mounted at `/member/profile`.
- **Not built:** Employers management (`/admin/employers`, `/officer/employers` are still
  `ComingSoon`) — lower priority than the modules above and out of scope for this pass; the
  backend endpoints already exist (see `resources/employers.py`, `API_DOCUMENTATION.md`).
- **Verified here:** `tsc -b --noEmit` across the whole frontend (clean); brace/paren balance
  check on all 11 touched/new `.tsx` files. **Not verified:** `vite build`/`npm run dev` (sandbox
  platform-binary limitation above), and nothing was clicked through against a live backend —
  do that next, on a machine with network access.

## Done and verified
- Calculation engine (`services/pension_calculator.py`): Decimal maths, documented
  assumptions, step-by-step explanation. 19 unit tests pass against known values.
- Ledger helpers (`services/ledger.py`): balance = sum of signed transactions.

## Phase 2 added (auth) - pure parts verified, API parts not yet run
- Verified (34 tests pass): JWT create/decode (expiry, tampering), role-permission
  matrix, object-level member access rule, email/password validators.
- Written, run `pytest` locally: `POST /auth/login` (lockout, uniform error),
  `GET /auth/me`, `POST /auth/change-password`, admin `GET/POST /users`,
  `PATCH /users/<id>`; permission decorators that re-check the user in the DB on
  every request; audit logging; API tests in `tests/test_api_auth.py` and
  `tests/test_contributions.py` (seed balances, no double posting, duplicate period).
- Fixed: BigInteger PKs now use an INTEGER variant on SQLite so tests can run.

## Session 2: integration audit + Members/Contributions screens
- **Blocker (unchanged):** this environment has no network access, so `pip install`/`npm install`
  cannot run here. Phase 1-5 backend "tests pass" figures are from the sandbox's pure-Python
  subset only (89 tests, no Flask/DB). **Nobody has run `pytest`, `flask db upgrade`, `flask seed`,
  `npm install`, or the frontend against a live backend yet.** Do this next, in order:
  ```
  cd backend && pip install -r requirements.txt && pytest
  flask db init && flask db migrate -m "initial" && flask db upgrade && flask seed
  flask run                                   # terminal 1
  cd frontend && npm install && npm run dev   # terminal 2 (proxies /api -> :5000)
  ```
  Log in as `officer@pms.demo` / `Demo@12345` (see `app/cli.py`) and click through Members and
  Contributions. Report back anything that breaks - that's real signal this session couldn't get.
- **Contract bugs found and fixed by static diffing (frontend types vs backend responses), without
  running anything:**
  - `AuditorDashboard`/`types/api.ts` expected `reconciliation.{is_balanced,verified_total,
    ledger_total,unposted_verified_count,orphan_transaction_count}`; `dashboard_calc.reconcile()`
    only returned `{status,difference,verified_without_postings,orphan_postings}`. Fixed by adding
    the missing keys to `reconcile()` (additive, old keys kept, no test changes needed).
  - `OfficerDashboard`'s pending-contributions table read `c.account_id/year/month`, which
    `contribution_dict()` never sends (it sends `member_name`, `membership_number`, `period_start`).
    Fixed the table to use the real fields.
  - `/members/{id}/missing-contributions` returns `{member_id,from,to,missing:[]}` - no `total`.
    Caught this one while writing `MemberProfile.tsx` before it shipped; added the correctly-shaped
    `MemberMissingResponse` type instead of reusing the paginated `/contributions/missing` shape.
  - Removed the `/admin/contributions` nav link and route: the permission matrix never gave admin
    `contributions:read`, so that page would 403 for every admin. Admin's `Members` link now points
    at a read-only `MembersPage` (no register button); Auditor still has its own contributions view
    via `/auditor/contributions` (unchanged, still a placeholder - see below).
- **Built:** `pages/shared/MembersPage.tsx` (search/filter/pagination; register form when
  `canManage`), `pages/shared/MemberProfile.tsx` (profile, ledger-derived account totals,
  contribution history, missing-period list), `pages/officer/ContributionsPage.tsx` (filter,
  record with debounced member search and salary-rule defaults, verify/reject with an audited
  reason). Wired at `/officer/members(+/:id)`, `/admin/members(+/:id)`, `/officer/contributions`.
- **Verified here:** backend pure-test suite re-run after the `reconcile()` change (still 89/89).
  Bracket/brace balance check on all 4 touched `.tsx` files (no syntax typos). **Not verified:**
  TypeScript compiles (`tsc`) and the pages actually render - both need `npm install`, which needs
  network this sandbox doesn't have.

## Phases 4-5 added (calculator, rules, audit, dashboards, reports, AI)
- Verified here (89 unit tests pass in total): calculator input prep, rule validation, dashboard
  month bucketing, reconciliation logic, running balances, **real PDF and Excel rendering**
  (valid files, numeric cells, spreadsheet formula-injection guard, special characters), and the AI
  layer (classification, data minimisation, fallback, provider failure fallback, request format,
  prompt-injection text kept out of the system prompt).
- Written, run `pytest` locally: calculator, rules, audit-log, dashboard, reports and AI endpoints
  and 29 API tests (`tests/test_api_phase45.py`) covering permissions, dashboard totals vs ledger,
  tamper detection, report filters/exports, AI privacy and rate limiting.
- Not tested against a real LLM: the Anthropic provider is tested only against a fake HTTP layer.
  Reports are generated on demand, not stored as files.

## Phase 3 added (members / contributions)
- Verified (49 unit tests pass in total): period maths incl. leap years and missing-month
  detection, identifier formats, member validation (age 18-75, formats, injection chars,
  all errors reported together).
- Written, run `pytest` locally: employer, member and contribution endpoints (see
  API_DOCUMENTATION.md); member registration creates the account in one transaction;
  duplicate national ID / name+DOB blocked; record -> verify/reject workflow; verified records
  cannot be edited or rejected; members can only reach their own data (404 otherwise);
  `tests/test_api_members.py` (18 tests).

## Done, NOT yet run (needs `pip install -r requirements.txt` locally)
- 13 SQLAlchemy models revised: membership numbers, employer link, contribution
  status workflow, unique (account, period) constraint, append-only ledger,
  audit log with JSON details, AI messages.
- `services/contribution_service.verify_contribution` - the only path that posts to
  the ledger (row lock + single transaction).
- `flask seed` - roles, pension rules, synthetic demo users/members/contributions.
- App factory with CORS, `.env.example`, updated `requirements.txt`.

## Not started / outstanding
Remaining frontend modules (members, contributions, calculator, reports, assistant, admin
screens — see below); frontend tests; running the backend suite and migrations locally
(`flask db init/migrate/upgrade`); deployment notes.

## Frontend — done this phase
- Fixed the build: added the missing `tsconfig.json`, `index.html`, `postcss.config.js`, the
  `@` path alias in `vite.config.ts`, and the dependencies `App.tsx`/the ui/ components needed
  (`@radix-ui/react-*`, `class-variance-authority`, `clsx`, `tailwind-merge`, `tailwindcss-animate`,
  `lucide-react`) but that were missing from `package.json`. Removed the stale
  duplicate `tailwind.config.cjs` that was shadowing the real design-system config and breaking
  the Tailwind build. `npm install`, `tsc -b --noEmit` and `vite build` all pass clean.
- Removed the broken `Signup`/`Dashboard` imports and the placeholder `Sidebar.tsx`
  (`@heroicons/react` was never a dependency). Public `/signup` is gone — accounts are
  admin-provisioned only, matching the role model.
- `Login.tsx` now calls `POST /auth/login` for real, stores the JWT, and `AuthContext`
  (`src/store/AuthContext.tsx`) hydrates `GET /auth/me` on load and exposes `login`/`logout`.
  `src/api/client.ts` is an axios instance that attaches the token and redirects to `/login`
  on a 401.
- New themed app shell (`src/layouts/AppShell.tsx` + `Topbar.tsx`): a dark command-portal-style
  top bar (home mark, live-clock eyebrow + page title, centred pill nav, avatar/notifications/
  logout), built from the dark-teal + yellow-accent tokens already in `index.css`, with a
  slide-in drawer nav for small screens. Per-role nav items live in `src/layouts/navConfig.ts`.
- `ProtectedRoute` guards every authenticated route by role and bounces unauthenticated visitors
  to `/login`, preserving where they were headed.
- Built the four role dashboards (`src/pages/{admin,officer,auditor,member}/*Dashboard.tsx`),
  each calling the real `GET /dashboard` and rendering its role-specific shape from
  `resources/dashboard.py` exactly (KPI cards, a 12-month contribution trend chart via
  Chart.js, and a recent-activity/pending-items table) — no hardcoded figures.
- `LandingPage.tsx` rewritten in the same theme as a public marketing page.
- Every other nav link (members, contributions, calculator, reports, rules, users, audit logs,
  assistant, profile) routes to a themed `ComingSoon` placeholder instead of 404ing, so
  navigation is fully clickable while those screens are built out.

## Known frontend issues (current)
- Only the four dashboards do real data fetching; every other module listed above is a
  placeholder screen, not a working page.
- No frontend tests yet (component or e2e).
- Not yet checked end-to-end against a running backend (CORS, proxy target in
  `vite.config.ts` assumes the backend on `localhost:5000`); `npm run dev` / `build` have only
  been verified to compile and bundle cleanly in isolation.
- Reports (PDF/Excel download), the AI assistant chat UI, and admin user/rule management are
  unbuilt.

## Design direction
Dark-teal + yellow accent, taken from the supplied screen recording (a command-portal style UI)
and present as tokens in `frontend/src/index.css`; the new `Topbar`/`AppShell` apply that same
look (dark header, pill nav with an amber active state, avatar cluster) to this project.
