---
title: "Pension Management System — Progress Report (Final)"
subtitle: "SWE4040 A · Software Construction and Development"
---

**Group members:** [names and student IDs] **Reporting period:** project start to [date]

# 1. Introduction

This report updates the earlier progress report. At that point the requirements, architecture and initial database and backend were in place and the modules were being integrated. The system is now feature-complete, has been through quality, security and documentation passes, and is being prepared for presentation and deployment.

# 2. Change from the previous report: database

The earlier report named MySQL as the database. During development the team decided to use **SQLite** instead (recorded in the project documents). SQLite needs no server, makes the system easy to run on any machine for demonstration, and is adequate for the intended scale. The data model, migrations and ledger logic are unchanged by this decision, and the limits of SQLite (one writer at a time) are documented in the deployment guide.

# 3. Work completed

| Stage | Outcome |
|---|---|
| Planning and requirements | Roles, functional and non-functional requirements, three-tier architecture, development plan |
| Foundation | Database schema and migrations, Flask application structure, authentication and role permissions |
| Core modules | Member and employer management, contribution recording and verification, append-only ledger, pension accounts |
| Calculation and reporting | Projection engine (decimal arithmetic), saved calculations, six report types with PDF and Excel export |
| Integration | React front end connected to the API; every navigation item on every role opens a working screen |
| Assistant | Rule-based assistant with a hand-written knowledge base and strict privacy rules; optional external model |
| Security hardening | Login rate limit, account lock, token revocation, forced password change, security headers, audit log |
| Quality passes | Removal of made-up figures and placeholder text, single sources of truth for constants and rates, repository hygiene |
| Benefits and interest | Beneficiaries, retirement and death claims with maker-checker approval, monthly interest crediting |
| Delivery | Docker Compose, Dockerfiles, nginx, CI workflow, README, test plan, deployment guide |
| **Final presentation preparation (this period)** | See section 4 |

# 4. Final preparation activities

* **Interface clean-up:** the currency code, API proxy target and landing-page footer are now configuration values instead of literals scattered through the code. Currency formatting uses one function; field labels read the same configured currency.
* **Dependency clean-up:** the unused MySQL driver and cryptography package were removed from the runtime requirements, and the test framework moved to the development requirements, giving a smaller and more accurate production image.
* **Production safety:** seeding demo users in production now refuses to run without an explicit demo password, in addition to the existing refusal to start with default secrets.
* **Repository tidying:** empty directories removed; environment examples added for the front end.
* **Documentation:** full project, progress, architecture, quality/testing/security reports and a presentation guide produced from the code and existing documents.

# 5. Current status against the plan

| Item | Status |
|---|---|
| Authentication, users, roles | Complete |
| Members and employers | Complete |
| Contributions and ledger | Complete |
| Calculator and reports | Complete |
| Dashboards (four roles) | Complete |
| Benefits, beneficiaries, interest | Complete |
| Assistant | Complete (rule-based; external model optional and not tested live) |
| Containerised deployment | Delivered; needs a first run on a networked machine |
| Automated verification of the latest changes | **Pending** (see section 6) |

# 6. Verification status (honest summary)

The most recent changes were prepared in an environment without network access or installed dependencies. Compilation of all Python code was checked there. The full back-end test suite, the migration check, the front-end type check and production build, `npm audit`, and the manual role-by-role test plan have **not yet been run against the latest code** and must be executed before the presentation. An earlier full back-end run on the developer machine passed 154 tests.

# 7. Risks and issues

| Risk | Mitigation |
|---|---|
| Latest code not yet built or tested | Run the verification checklist in the Quality Report first |
| `npm audit` reported 4 vulnerabilities earlier | Run `npm audit fix` and review the result |
| Assistant provider never tested against a live model | Demonstrate in the default rule-based mode, which needs no key |
| Single-process rate limiter | Deploy with one host, as documented |

# 8. Next steps

1. Run the verification checklist and fix anything it reveals.
2. Complete the manual test plan once per role.
3. Rehearse the demo using the presentation guide.
4. Deploy with Docker Compose using real secrets.
5. Submit the reports and source repository.

# 9. Team coordination

Git and GitHub continue to be used for the shared codebase, with regular merges and discussions to review completed work and assign remaining tasks. [Add any team-specific notes: who presents which section, who owns which module.]
