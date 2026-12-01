---
title: "Pension Management System — Project Report"
subtitle: "SWE4040 A · Software Construction and Development · USIU-Africa"
---

**Group members:** [names and student IDs] **Instructor:** [name] **Submission date:** [date]

# 1. Executive summary

The Pension Management System (PMS) is a web application that manages the life cycle of an occupational pension scheme: registering members and employers, recording and verifying monthly contributions, keeping a tamper-resistant ledger of each member's pension account, projecting retirement benefits, paying out benefit claims, crediting interest, and producing reports. A rule-based assistant answers pension questions and can optionally call an external language model.

The system is built as a three-tier application: a React + TypeScript front end, a Flask REST API, and a SQLite database. Four roles (administrator, pension officer, auditor, member) are enforced on the server for every protected route. All monetary arithmetic uses exact decimals, and every change to financial or security-relevant data is written to an audit log.

# 2. Problem statement and objectives

Manual pension administration (spreadsheets and paper files) is error-prone: contributions are missed or double-counted, balances cannot be reconciled, and there is no reliable audit trail. The project aims to provide a single trusted system that:

1. Registers members and employers with validated data.
2. Records contributions once per member per period and posts them to an append-only ledger only after verification.
3. Derives balances from the ledger rather than storing them, so they can always be reconciled.
4. Projects retirement income transparently, showing every assumption.
5. Controls who can see and do what, and records who did it.
6. Produces statements and management reports as PDF and Excel.
7. Offers members a safe, read-only assistant for pension questions.

# 3. Requirements

## 3.1 Functional requirements

| Area | Requirement |
|---|---|
| Authentication | Email and password sign-in, account lock after repeated failures, per-IP rate limit, logout with server-side token revocation, forced password change for admin-set passwords |
| Users and roles | Admin creates, disables and re-roles users and resets passwords; four roles with a permission matrix |
| Members and employers | Create, edit, search and deactivate; unique national ID and membership number; employer registration |
| Contributions | Record per period, verify or reject with a reason, block duplicate periods, list missing periods |
| Accounts and ledger | One account per member; append-only transactions; balance equals the sum of transactions |
| Calculator | Projected balance and monthly benefit using configurable rules; save and view history |
| Benefits | Retirement and death claims with maker-checker approval; beneficiaries with shares totalling 100% |
| Interest | Monthly crediting at the configured annual rate, once per account and month |
| Reports | Members, contributions, employer, monthly summary, statement and projection reports as table, PDF and Excel |
| Dashboards | Live role-specific figures for each of the four roles |
| Assistant | Pension Q&A for members; account answers use only the member's own data |
| Audit | Searchable audit log of sensitive actions |

## 3.2 Non-functional requirements

* **Correctness:** decimal arithmetic, database transactions, uniqueness constraints that make double-processing impossible.
* **Security:** server-side authorisation, hashed passwords, token revocation, security headers, no secrets in code.
* **Maintainability:** pure business-rule modules separated from I/O, a single source of truth for constants and rates, migrations for every schema change.
* **Usability and accessibility:** role-specific navigation, adjustable text size, high-contrast mode and reduced-motion mode.
* **Portability:** runs locally with no database server; containerised deployment provided.

# 4. Methodology

The team followed a scaled Agile Lean approach with self-organised work division and a 19-day implementation plan. Essential features were built first (authentication, members, contributions) because later modules depend on them, then calculation, reporting, benefits and the assistant. Each module was integrated and checked before the next was added. Git and GitHub were used for version control, with regular merges and progress discussions. Development was assisted by an AI coding assistant working under a written efficiency protocol (targeted file inspection, minimal diffs, verification before reporting).

# 5. System design

Detailed design is in the Architecture Report. In summary:

* **Presentation tier:** React 18, TypeScript, Vite, Tailwind CSS, React Router, Chart.js, Axios.
* **Application tier:** Flask 3 with Flask-RESTX, organised into resources (HTTP), services (business logic), models (persistence) and auth (permissions).
* **Data tier:** SQLite through SQLAlchemy, with Alembic migrations (Flask-Migrate).

## 5.1 Key design decisions

| Decision | Reason |
|---|---|
| Balance is **derived** from the ledger, never stored | Removes a whole class of reconciliation errors; the ledger is the single source of truth |
| Ledger is **append-only**; corrections are new rows | Preserves the audit trail |
| `UNIQUE(account, period)` on contributions and `UNIQUE(contribution, source)` on transactions | Duplicate processing is rejected by the database itself |
| Permissions live in one backend matrix | Hiding menus in the UI is cosmetic only; every route is checked on the server |
| Business rules (rates, retirement age, interest) are stored in `pension_rules` | Admin can change them without code changes; every change is audited |
| Pure calculation modules (no I/O) | Easy to test against independently computed values |
| The assistant is read-only and has no tools | It can never modify a balance |
| **SQLite replaced MySQL** (decision recorded in Session 6) | No server to install, simple demo and deployment; sufficient for the expected scale |

# 6. Implementation

## 6.1 Back end

About 4,000 lines of Python in `backend/app`: 14 REST namespaces under `/api/v1` (auth, users, members, employers, contributions, calculator, rules, audit-logs, dashboard, reports, ai, benefits, interest, health), 18 database tables, and a services layer containing the pension calculator, ledger, benefit and interest rules, reporting builders and renderers (PDF via ReportLab, Excel via openpyxl), and the AI layer (classifier, rule-based knowledge base, optional provider).

## 6.2 Front end

About 4,400 lines of TypeScript/React: a public landing page, login, role-based shell and navigation, four dashboards, and screens for members, contributions, employers, calculator, reports, benefit claims, beneficiaries, interest, rules, users, audit logs, assistant and password change. Currency, API base URL and footer text are configurable, with no figures hard-coded in the interface.

## 6.3 Business rules at a glance

| Rule | Default |
|---|---|
| Employee contribution | 7.5% of monthly salary |
| Employer contribution | 10.0% of monthly salary |
| Normal retirement age | 60 |
| Default annual return (projections) | 7% |
| Annuity rate / payout years | 6% / 20 years |
| Annual interest credited | 8%, applied monthly |

All are editable by an administrator within validated ranges.

## 6.4 Projection formula

With current verified balance *B*, monthly contribution *C*, monthly rate *i = r/12* and *n* months, the projected balance is *FV = B(1+i)^n + C((1+i)^n − 1)/i* (and *B + Cn* when *i = 0*). Monthly income is a drawdown annuity *P = FV·j / (1 − (1+j)^−m)*. Contributions are assumed paid at month end; inflation, tax, fees and salary growth are ignored, and results are labelled as illustrative simulations.

# 7. Testing and quality

The back end has 13 test modules covering authentication, security, members, contributions, calculator, reporting, benefits, interest and the assistant. An earlier full run on the developer machine passed 154 tests. Continuous integration (GitHub Actions) runs the test suite with an 80% coverage gate, a migration check on a fresh database, the front-end type check and build, and a dependency audit. See the Quality, Testing and Security Report for the evidence level of each claim and the manual test plan.

# 8. Results

* All four roles have working, API-backed screens; there are no placeholder pages.
* The full contribution workflow (record, verify, ledger posting, statement) works end to end.
* Benefit exit (claim, approval, ledger debit, account closure) and monthly interest are implemented with documented assumptions.
* The project can be started with a single `docker compose up --build` or with the provided Windows scripts.

# 9. Limitations and future work

* Claims pay the whole balance as a lump sum; there are no partial withdrawals, annuity payments, tax or fees.
* Interest is a flat configurable rate, not an investment return.
* Password reset is administrator-driven; there is no email flow.
* The login rate limiter is held in process memory, so deployment must use a single server process group.
* SQLite allows one writer at a time; a move to a client-server database would be needed for large scale.
* No front-end automated tests; the AI provider has been tested only against a simulated HTTP layer.
* Bulk CSV remittance, notifications and stored report history are out of scope for this release.

# 10. Conclusion

The PMS delivers a coherent, secure and auditable pension administration workflow with a clear separation of concerns and a design that makes the most damaging errors (duplicate contributions, unreconcilable balances, unauthorised access) structurally difficult. The remaining work is verification on a networked machine and the scale-related items listed above.

# Appendix A — Demo accounts

| Role | Account |
|---|---|
| Administrator | admin@pms.demo |
| Pension officer | officer@pms.demo |
| Auditor | auditor@pms.demo |
| Members | amina@pms.demo, brian@pms.demo, chloe@pms.demo, daniel@pms.demo, esther@pms.demo |

The password is the value of `SEED_DEMO_PASSWORD`. All data is synthetic.
