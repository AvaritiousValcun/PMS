::: {custom-style="CoverSmall"}
UNITED STATES INTERNATIONAL UNIVERSITY – AFRICA
:::

::: {custom-style="CoverSmall"}
[School / Department]
:::

::: {custom-style="CoverGap"}
 
:::

::: {custom-style="CoverTitle"}
PENSION MANAGEMENT SYSTEM
:::

::: {custom-style="CoverSmall"}
A web-based system for managing pension members, contributions, benefits and reports
:::

::: {custom-style="CoverGap"}
 
:::

::: {custom-style="CoverSmall"}
SWE4040 A: Software Construction and Development
:::

::: {custom-style="CoverSmall"}
Final Project Report
:::

::: {custom-style="CoverGap"}
 
:::

| Group member | Student ID |
|---|---|
| [Full name] | [ID number] |
| [Full name] | [ID number] |
| [Full name] | [ID number] |
| [Full name] | [ID number] |

::: {custom-style="CoverGap"}
 
:::

::: {custom-style="CoverSmall"}
Course instructor: [Name]
:::

::: {custom-style="CoverSmall"}
Submission date: [Day Month Year]
:::

# Declaration {.unnumbered}

We declare that this report and the Pension Management System it describes are our own work, produced as part of the course SWE4040 A: Software Construction and Development. Where we have used the ideas, documentation or tools of others, including software libraries and an AI coding assistant, we have acknowledged them in the text and in the references. The data used in the system is synthetic and contains no real personal or financial information. This work has not been submitted for any other course or award.

| Name | Signature | Date |
|---|---|---|
| [Full name] | | |
| [Full name] | | |
| [Full name] | | |
| [Full name] | | |

# Acknowledgements {.unnumbered}

We thank our course instructor, [name], for guidance on software construction practice and for the feedback that shaped the scope of this project. We also thank our classmates who tested early versions of the interface, and the open-source communities behind React, Flask, SQLAlchemy and the other tools on which the system is built. Finally, we are grateful to our families and friends for their patience and support during the implementation period.

# Abstract {.unnumbered}

Pension schemes depend on accurate records. Contributions must be recorded once, in the right period, against the right member, and balances must always be traceable to the transactions behind them. Where these records are kept in spreadsheets and paper files, contributions are missed or counted twice, balances cannot be reconciled and nobody can say who changed what.

This report describes the design, construction and testing of the Pension Management System (PMS), a web application that manages the life cycle of an occupational pension scheme. The system registers members and employers, records and verifies monthly contributions, keeps an append-only ledger from which every balance is derived, projects retirement benefits with a transparent calculator, processes retirement and death benefit claims using a maker-checker approval, credits monthly interest, and produces statements and management reports in PDF and Excel formats. A rule-based assistant answers pension questions and can optionally call an external language model, but it has no ability to change any balance.

The system uses a three-tier architecture: a React and TypeScript front end, a Flask REST API in Python, and a SQLite database accessed through SQLAlchemy. Four roles (administrator, pension officer, auditor and member) are enforced by the server on every protected route. Money is handled with exact decimal arithmetic, duplicate processing is prevented by database constraints, and sensitive actions are written to an audit log. The project followed a scaled Agile Lean approach over a 19-day implementation plan, with continuous integration, migrations and containerised deployment.

The result is a complete, role-based system with working screens for every function, supported by automated tests, a manual test plan and deployment files. The main limitations are the lump-sum-only benefit model, a flat interest rate, administrator-driven password recovery and the single-writer nature of SQLite. These are documented, together with the path for addressing each of them.

**Keywords:** pension management, contribution ledger, role-based access control, Flask, React, decimal arithmetic, audit trail.

# Table of Contents {.unnumbered}

[[TOC]]

# List of Figures {.unnumbered}

| Figure | Title |
|---|---|
| 5.1 | Three-tier architecture of the PMS |
| 5.2 | Entity-relationship overview |
| 5.3 | Contribution recording and verification workflow |
| 5.4 | Benefit claim workflow |

# List of Tables {.unnumbered}

| Table | Title |
|---|---|
| 1.1 | Project objectives |
| 3.1 | Development tools |
| 3.2 | Project risks and responses |
| 4.1 | System actors |
| 4.2 | Functional requirements |
| 4.3 | Non-functional requirements |
| 4.4 | Role permission matrix |
| 4.5 | Business rules and default values |
| 5.1 | Main database tables |
| 5.2 | Data integrity guarantees |
| 5.3 | Security controls |
| 5.4 | REST API namespaces |
| 6.1 | Back-end modules |
| 6.2 | Implementation challenges and solutions |
| 7.1 | Test levels |
| 7.2 | Functional test cases |
| 7.3 | Security test cases |
| 7.4 | Requirements traceability |
| 7.5 | Final verification record |
| 9.1 | Limitations and proposed improvements |

# List of Abbreviations {.unnumbered}

| Abbreviation | Meaning |
|---|---|
| API | Application Programming Interface |
| CI | Continuous Integration |
| CORS | Cross-Origin Resource Sharing |
| CRUD | Create, Read, Update, Delete |
| DB / DC | Defined Benefit / Defined Contribution |
| ERD | Entity-Relationship Diagram |
| JSON | JavaScript Object Notation |
| JWT | JSON Web Token |
| KES | Kenya Shilling |
| ORM | Object-Relational Mapper |
| PMS | Pension Management System |
| RBAC | Role-Based Access Control |
| REST | Representational State Transfer |
| SPA | Single-Page Application |
| UI / UX | User Interface / User Experience |

# Introduction

## Background

A pension scheme collects money from members and their employers over many years and pays it back as retirement income. In a defined contribution scheme, which is the model used in this project, each member has an individual account. The account grows through contributions and investment returns, and the benefit at retirement depends on what has accumulated. Because the promise to the member is simply "your account balance", the accuracy of every contribution record is the whole basis of trust in the scheme.

Pension administration is therefore mainly a record-keeping problem. A scheme with a few thousand members receives tens of thousands of contributions a year, each of which has to be matched to the correct member and month, checked against the employer's remittance, and reflected in the member's statement. In Kenya, occupational schemes operate under the Retirement Benefits Act and are supervised by the Retirement Benefits Authority, which expects schemes to keep reliable member records and to report accurately (Republic of Kenya, 1997). The project does not model the full legal regime, but it is shaped by the same expectations: accuracy, accountability and member access to information.

## Problem statement

Smaller schemes and administrators often rely on spreadsheets and paper files. This creates recurring problems:

1. Contributions are missed for some members or months and are noticed late.
2. The same contribution is entered twice, or posted to the wrong period.
3. A balance is typed or calculated by hand, so it cannot be traced to the transactions behind it.
4. Anyone with the file can change anything, and there is no record of who did so.
5. Members cannot easily see their own position or estimate their retirement income, so they ask staff, which adds to the workload.

A system is needed that makes these errors structurally difficult rather than relying on staff to be careful.

## Aim and objectives

The aim of the project is to design and build a secure, web-based Pension Management System that supports the main administrative work of a defined contribution pension scheme.

| No. | Objective |
|---|---|
| 1 | Provide role-based access for administrators, pension officers, auditors and members. |
| 2 | Register and manage members and employers with validated data. |
| 3 | Record contributions once per member and period, and post them to the ledger only after verification. |
| 4 | Derive every balance from an append-only ledger so that balances can always be reconciled. |
| 5 | Project retirement benefits with a transparent calculator that shows its assumptions. |
| 6 | Support retirement and death benefit claims with maker-checker approval, and credit monthly interest. |
| 7 | Produce statements and management reports as tables, PDF and Excel. |
| 8 | Provide a safe, read-only assistant that answers pension questions. |
| 9 | Record sensitive actions in an audit log and enforce permissions on the server. |
| 10 | Deliver the system with automated tests, documentation and containerised deployment. |

: Table 1.1: Project objectives

## Scope

**In scope:** authentication and user administration; member and employer management; contribution recording, verification and rejection; pension accounts and the transaction ledger; the calculator and saved projections; beneficiaries, retirement and death claims; monthly interest; six report types; role-specific dashboards; the assistant; the audit log; configurable pension rules; tests, documentation and deployment files.

**Out of scope:** real personal or financial data; integration with banks or payment systems; tax, fees and partial withdrawals; annuity payments over time; investment portfolio management; email or SMS notification; bulk file remittance; and a legally complete implementation of the Retirement Benefits Act. These were excluded because they would change the financial rules or the database design and were not needed to demonstrate the core workflow.

## Significance

For a scheme administrator, the system shows how duplicate and missing contributions can be prevented, how balances can be made traceable, and how responsibilities can be separated between staff roles. For members, it provides a clear view of their balance, contribution history and estimated retirement income. For the team, the project is a practical exercise in software construction: layered design, version control, testing, security and deployment.

## Organisation of the report

Chapter 2 reviews the concepts and technologies behind the system. Chapter 3 describes the methodology. Chapter 4 sets out the requirements. Chapter 5 presents the design, and Chapter 6 the implementation. Chapter 7 reports testing and evaluation. Chapter 8 covers deployment and use, and Chapter 9 gives conclusions, limitations and recommendations. Appendices contain demo accounts, environment settings, an API summary, a screenshot checklist and the team contribution record.

# Literature Review

## Pension schemes and the record-keeping problem

Pension schemes are commonly grouped into defined benefit (DB) and defined contribution (DC) arrangements. In a DB scheme the sponsor promises a benefit, often based on salary and years of service, and carries the investment risk. In a DC scheme the member's benefit is the accumulated value of an individual account, so the investment risk is borne by the member. The PMS follows the DC model because it maps directly to individual accounts, contributions and ledgers, and because it keeps the calculation rules understandable for a course project.

Whatever the model, administrators must keep three kinds of record: member data, contribution data and benefit data. Errors in any one of them reach the member as a wrong statement. This is why good record-keeping practice emphasises completeness (every contribution recorded), accuracy (correct amounts and periods) and traceability (the ability to show where a figure came from).

## Existing practice and gaps

Smaller administrators frequently use spreadsheets because they are familiar and free. Their weaknesses are well known: formulas are overwritten, versions diverge, and access cannot be controlled at row level. Commercial pension administration platforms solve these problems but are expensive and complex, and their internals are not available for study. There is room for a smaller system whose design makes the main integrity rules explicit and testable. The gap this project addresses is therefore a compact, open, well-tested reference implementation that combines strict record-keeping, role separation and an understandable projection model.

## Ledger-based accounting

The core idea borrowed from accounting is that a balance should be derived from a list of dated, signed transactions rather than stored as a number that is edited in place. If a figure is derived, it can always be recomputed and checked. If the list of transactions is append-only, a mistake is corrected by a new entry and the history of the correction remains visible. This approach underlies double-entry bookkeeping and is widely used in financial software. In the PMS the transaction table plays this role, and the balance of an account is the sum of its transaction amounts.

## Exact arithmetic for money

Binary floating-point numbers cannot represent many decimal fractions exactly, so repeated additions and percentages produce small errors that accumulate. Financial software therefore uses decimal arithmetic with a defined rounding rule. Python provides a Decimal type with configurable precision (Python Software Foundation, 2024), and SQL databases provide fixed-point numeric types. The PMS uses Decimal throughout the back end, stores amounts as numeric columns, and sends them to the browser as exact decimal strings.

## Architecture and web technologies

**Three-tier architecture.** Separating a system into presentation, application and data tiers allows each to change independently and places business rules in one controlled location (Fowler, 2002; Sommerville, 2016). The PMS uses this structure with a layered application tier (resources, services, models).

**REST.** Representational State Transfer describes an architectural style in which resources are addressed by URLs and manipulated with standard HTTP methods (Fielding, 2000). The PMS exposes a versioned REST API at `/api/v1`, documented interactively by Flask-RESTX.

**Single-page applications.** React builds the interface from components and updates the page without full reloads (React, n.d.). TypeScript adds static types, which allows the API contracts used by the front end to be checked at build time.

**Flask and SQLAlchemy.** Flask is a lightweight Python web framework (Pallets, n.d.), and SQLAlchemy is an object-relational mapper that lets the code work with tables as classes while keeping the SQL layer available (SQLAlchemy, n.d.). Alembic migrations, used through Flask-Migrate, give a versioned history of schema changes.

**SQLite.** SQLite is a serverless, file-based relational database that is widely deployed and fully transactional (SQLite, n.d.). Its main limitation is that it permits one writer at a time, which is acceptable at the scale of this project.

## Security concepts

**Role-based access control.** RBAC assigns permissions to roles and roles to users, which keeps authorisation rules compact and auditable (Sandhu et al., 1996). The PMS keeps one permission matrix on the server and applies it to every route; hiding a menu item in the interface is treated as cosmetic only.

**Token-based authentication.** JSON Web Tokens carry signed claims that let the server identify a caller without storing session data (Jones, Bradley and Sakimura, 2015). Because a token stays valid until it expires, the PMS adds server-side revocation through a token identifier, so that logging out ends a session immediately.

**Common web risks.** The OWASP Top 10 lists the most frequent application security failures, including broken access control, cryptographic failures and security misconfiguration (OWASP Foundation, 2021). The PMS responds with server-side permission checks, hashed passwords, restricted cross-origin access, security response headers, account lock-out, rate limiting and a start-up check that refuses default secrets in production.

## AI assistants in financial services

Language-model assistants can explain concepts and answer routine questions, which reduces the load on staff. In a financial setting they carry two risks: they may state wrong figures with confidence, and if connected to tools they might change data. The design adopted in this project limits both. The assistant has no tools and no write access, it classifies each question before deciding what data it may use, it only ever sees the signed-in member's own figures, and a built-in knowledge base answers when no external model is configured or the model fails.

## Summary

The literature points to a clear set of design principles for this project: derive balances from an append-only ledger; use exact decimal arithmetic; layer the application; enforce permissions on the server; and keep any AI component read-only. Chapters 4 to 6 show how these were applied.

# Methodology

## Development approach

The team followed a scaled Agile Lean approach. Work was organised in short iterations in which the most valuable features were built first, and waste (unused features, duplicated code, rework) was avoided. The team organised itself: tasks were divided according to members' skills and interests, with regular discussions to review progress and assign the next work (Beck et al., 2001).

The implementation was planned over 19 days. Authentication, member management and contribution recording were built first because every other feature depends on them. Calculation and reporting followed, then the front-end integration, the assistant, security hardening, and finally benefits and interest. Each module was integrated and checked before the next was added, so that problems between the layers were found early.

## Requirements gathering

Requirements were gathered by studying how pension schemes operate, by identifying the people who use such a system (administrators, officers, auditors and members) and by writing down what each of them must be able to do. They were refined as the modules were built and are recorded in `PROJECT_CONTEXT.md` and `API_DOCUMENTATION.md` in the repository.

## Tools and technologies

| Area | Tool | Purpose |
|---|---|---|
| Front end | React 18, TypeScript, Vite, Tailwind CSS, React Router, Chart.js, Axios | Interface, routing, charts, API calls |
| Back end | Python 3.12, Flask 3, Flask-RESTX, PyJWT, ReportLab, openpyxl | REST API, authentication, PDF and Excel reports |
| Database | SQLite, SQLAlchemy, Flask-Migrate (Alembic) | Storage, ORM, migrations |
| Testing | pytest, pytest-cov | Automated tests and coverage |
| Delivery | Docker, Docker Compose, nginx, gunicorn, GitHub Actions | Containers, serving, continuous integration |
| Collaboration | Git, GitHub, Visual Studio Code | Version control and editing |

: Table 3.1: Development tools

## Version control and coordination

Git and GitHub were used throughout. Members worked on separate tasks, merged regularly to limit conflicts, and used the repository history to see the current state of the project. Line endings and formatting were standardised with `.gitattributes` and `.editorconfig` so that members on different operating systems produced clean differences.

## AI-assisted development protocol

An AI coding assistant was used during implementation. To keep its work efficient and safe, the team wrote a working protocol that required the assistant to read the project documents first, inspect only the files relevant to a task, reuse existing code, make small targeted changes, verify before reporting, and never claim a test had passed without running it. The protocol also fixed non-negotiable rules for financial and security code: Decimal arithmetic, database transactions, duplicate prevention, server-side permissions, no secrets in front-end code, and no AI write access to balances. The team reviewed and remained responsible for all code.

## Risk management

| Risk | Likelihood | Response |
|---|---|---|
| Features depend on one another and delay the plan | Medium | Build the dependency chain first; integrate in small steps |
| Financial calculation errors | Medium | Decimal arithmetic; hand-calculated test values; pure calculation modules |
| Security weaknesses | Medium | Central permission matrix; security tests; production guards |
| Environment differences between team machines | High | Docker files, `.env.example`, scripts for Windows, LF line endings |
| Scope growth | High | Prioritise core workflow; list excluded features in `docs/KNOWN_GAPS.md` |
| Latest code not verified on a networked machine | Medium | Verification checklist before presentation (Chapter 7) |

: Table 3.2: Project risks and responses

## Ethical considerations

The system contains no real personal or financial data. All members, employers and amounts in the demonstration database are synthetic and are generated by the seed command. Passwords are hashed, secrets are read from environment variables, and the assistant is designed never to disclose another member's information. Projections are labelled as illustrative simulations and not as guaranteed benefits, so that a user is not misled about their retirement income.


# System Analysis and Requirements

## Stakeholders and actors

| Actor | Description | Main goals |
|---|---|---|
| Administrator | Manages the system itself | Create and manage users, change pension rules, approve or reject benefit claims, credit interest, review the audit log |
| Pension officer | Runs day-to-day administration | Register members and employers, record and verify contributions, request claims, run projections, generate reports |
| Auditor | Independent reviewer with read-only access | Inspect contributions, claims, the audit log and reports; reconcile totals |
| Member | A scheme member | View own profile, balance and contributions; manage beneficiaries; run own projection; get statements; ask the assistant |

: Table 4.1: System actors

## Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Users sign in with email and password; failed attempts are limited and accounts lock temporarily | High |
| FR-02 | Users can sign out, ending the session on the server, and change their own password | High |
| FR-03 | The administrator creates users, assigns roles, disables or enables accounts and resets passwords; admin-set passwords must be changed at next sign-in | High |
| FR-04 | Officers register, search, edit and deactivate members; national ID and membership number are unique | High |
| FR-05 | Officers create, edit and deactivate employers | Medium |
| FR-06 | Registering a member creates exactly one pension account | High |
| FR-07 | Officers record a contribution for a member and month; amounts default from salary and the contribution rules; a period can be recorded once | High |
| FR-08 | Officers verify or reject (with reason) a pending contribution; only verification posts to the ledger | High |
| FR-09 | The system lists members with no contribution for a given month | Medium |
| FR-10 | Balances are derived from the ledger and shown with employee and employer totals | High |
| FR-11 | The calculator projects the balance at retirement and a monthly benefit, shows its assumptions, and saves projections | High |
| FR-12 | Members nominate beneficiaries whose shares may not exceed 100% | Medium |
| FR-13 | Officers request retirement or death claims; an administrator approves or rejects; approval pays the full balance and closes the account | High |
| FR-14 | The administrator credits monthly interest, with a preview, once per account and month | Medium |
| FR-15 | Six reports (members, contributions, employer contributions, monthly summary, statement, projection) are available as a table, PDF and Excel | High |
| FR-16 | Each role has a dashboard of live figures | Medium |
| FR-17 | The administrator edits pension rules within validated ranges | High |
| FR-18 | Sensitive actions are written to an audit log that administrators and auditors can filter | High |
| FR-19 | Members can ask a read-only assistant general and account questions | Medium |
| FR-20 | Users can adjust text size, contrast and motion | Low |

: Table 4.2: Functional requirements

## Non-functional requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Correctness | Money uses Decimal arithmetic and fixed-point storage; rounding to cents happens once at the end of a calculation |
| NFR-02 | Integrity | Duplicate contributions and double posting are rejected by database constraints; verification is atomic |
| NFR-03 | Security | Permissions are enforced on the server for every protected route; passwords are hashed; secrets are in environment variables |
| NFR-04 | Accountability | Sensitive actions record who, what, when and from where |
| NFR-05 | Maintainability | Business rules live in pure modules separate from HTTP and database code; schema changes use migrations |
| NFR-06 | Configurability | Rates, retirement age and interest are stored as rules, not constants in code |
| NFR-07 | Usability | Role-specific navigation; clear error messages; accessibility settings |
| NFR-08 | Portability | Runs locally without a database server; containerised deployment provided |
| NFR-09 | Testability | Automated tests with a coverage gate in continuous integration |

: Table 4.3: Non-functional requirements

## Role permissions

The permission matrix below is implemented in `backend/app/auth/permissions.py`. A member's rights apply to their own records only.

| Permission area | Admin | Officer | Auditor | Member |
|---|:-:|:-:|:-:|:-:|
| Manage users and rules | ✓ | | | |
| View audit log | ✓ | | ✓ | |
| Read members and accounts | ✓ | ✓ | ✓ | own |
| Write members and employers | | ✓ | | |
| Record and verify contributions | | ✓ | | |
| Read contributions and transactions | | ✓ | ✓ | own |
| Run calculator | | ✓ | | own |
| Generate reports | | ✓ | ✓ | own |
| Request benefit claim | | ✓ | | |
| Approve benefit claim | ✓ | | | |
| Credit interest | ✓ | | | |
| Manage beneficiaries | | ✓ | | own |
| Use the assistant | | | | ✓ |

: Table 4.4: Role permission matrix

## Use cases

**UC-1 Record and verify a contribution (officer).** The officer chooses a member and a month. The system proposes amounts from the member's salary and the contribution rules and creates a pending record. A second attempt for the same period is refused. The officer verifies the record; the system posts the employee and employer amounts to the ledger in one transaction, marks the record verified and writes an audit entry. If the figures are wrong, the officer rejects it with a reason and the period may be submitted again.

**UC-2 Pay a benefit claim (officer and administrator).** The officer requests a retirement or death claim. Pending contributions must have been resolved. For a death claim, active beneficiaries must total exactly 100%. The administrator, who must not be the requester, approves the claim. The system writes the ledger debit and payout rows in one transaction and closes the account. Rejection records a reason.

**UC-3 View position and project retirement (member).** The member opens the dashboard for the balance and contribution split, uses the calculator with the default rules or their own figures, and downloads a statement.

**UC-4 Audit (auditor).** The auditor filters the audit log by action, user or date, compares the verified total with the ledger total on the dashboard, and downloads reports.

## Business rules

| Rule | Default | Meaning |
|---|---|---|
| `employee_contribution_rate` | 7.5% | Employee share of monthly salary |
| `employer_contribution_rate` | 10.0% | Employer share of monthly salary |
| `normal_retirement_age` | 60 | Age from which retirement claims are allowed and projections end |
| `default_annual_return` | 7% | Default simulated annual return |
| `annuity_rate` | 6% | Annual rate used when drawing down the pot |
| `default_payout_years` | 20 | Years over which the pot is drawn down |
| `annual_interest_rate` | 8% | Annual interest, credited monthly at one twelfth |

: Table 4.5: Business rules and default values

Other rules: a claim pays the whole balance as a lump sum and closes the account; the ledger is append-only; interest is credited only for completed months and only once per account and month; and a member can never be linked to more than one pension account.

## Assumptions and constraints

The system uses synthetic data only. Secrets must be supplied through environment variables. The system must run locally without cloud services. The technology stack is React with TypeScript, Flask and SQLite. All amounts are in Kenya Shillings by default, configurable for display.

# System Design

## Architecture

The system follows a three-tier architecture. The browser runs a React single-page application. It calls a Flask API over HTTPS using JSON and a bearer token. The API reads and writes a SQLite database through SQLAlchemy. In deployment, nginx serves the built front end and forwards `/api/` requests to the API running under gunicorn.

![Figure 5.1: Three-tier architecture of the PMS](fig/architecture.png){width=85%}

The application tier has four layers with a strict direction of dependency. Resources handle HTTP: they read input, check the caller's permission, call a service and shape the response. Services contain the business rules. Models map tables to classes. The auth package holds token handling, the permission matrix and the route decorators. Pure modules such as the pension calculator, benefit rules and interest calculation perform no input or output, which makes them easy to test against hand-calculated values.

## Database design

The database has 18 tables. Figure 5.2 shows the core relationships and Table 5.1 describes the main tables.

![Figure 5.2: Entity-relationship overview](fig/erd.png){width=95%}

| Table | Key columns and constraints |
|---|---|
| users | email (unique), password hash, status, failed login count, lock time, must-change-password flag |
| roles, user_roles | Role names (admin, officer, auditor, member) and the user-role link |
| revoked_tokens | Token identifier and expiry of tokens ended by logout or refresh |
| employers | Name, unique registration number, status |
| members | Unique membership number and national ID, date of birth, monthly salary, employer, status (active, inactive, retired, deceased) |
| pension_accounts | One per member (unique), unique account number, status |
| contributions | Account, period start and end, employee and employer amounts (non-negative), unique reference code, status (pending, verified, rejected), recorder and verifier |
| transactions | Append-only ledger: account, contribution, type, source, signed amount, unique reference |
| beneficiaries | Nominee name, relationship, share percent, active flag (soft delete) |
| benefit_claims, benefit_payouts | Claim type, status, requester and approver, gross amount, payee rows |
| pension_rules | Key, value, last updater |
| pension_calculations | Saved inputs, results and methodology text |
| reports | Report type, generator, parameters |
| audit_logs | Actor, action, entity, details (JSON), IP address, time |
| ai_conversations, ai_messages | Assistant sessions and messages with answer type |

: Table 5.1: Main database tables

### Integrity guarantees

| Guarantee | Mechanism |
|---|---|
| One contribution per account and period | Unique constraint on account, period start and period end |
| A contribution posts once per source | Unique constraint on contribution and source in the ledger |
| No negative contribution | Check constraint on both amounts |
| One account per member | Unique constraint on member |
| No duplicate identities | Unique email, national ID, membership number and account number |
| Exact money values | Numeric columns; decimal strings in the API |
| Balance cannot drift | Balance is never stored; it is the sum of the ledger |

: Table 5.2: Data integrity guarantees

## The ledger and contribution workflow

A contribution passes through three states: pending, verified or rejected. Only verification writes to the ledger, and it does so in one database transaction that also changes the status and writes the audit entry. If any step fails, the transaction is rolled back, so a contribution is never half-posted.

![Figure 5.3: Contribution recording and verification workflow](fig/workflow.png){width=95%}

## Benefit claims and interest

![Figure 5.4: Benefit claim workflow](fig/claims.png){width=95%}

A claim follows the maker-checker principle: the person who requests a payment is not the person who approves it. Approval pays the whole balance as a lump sum. For a death claim the balance is divided between beneficiaries by share, rounded to the cent so that the payouts add up exactly to the balance. Interest is calculated monthly at one twelfth of the annual rate on the balance at the start of the month, so earlier interest compounds.

## Calculation design

The projection engine uses these steps, all in Decimal arithmetic:

1. Monthly contribution C is the sum of employee and employer contributions, assumed paid at the end of each month.
2. With annual return *r*, the monthly rate is *i = r / 12*, and *n* is the number of months to retirement.
3. The projected balance is *FV = B(1 + i)^n + C((1 + i)^n − 1) / i*, where *B* is the current verified balance. If *i = 0*, then *FV = B + Cn*.
4. The monthly benefit draws the pot down over *m* months at monthly annuity rate *j*: *P = FV · j / (1 − (1 + j)^−m)*, or *FV / m* when *j = 0*.

Inflation, tax, fees and salary growth are excluded, and every result carries a disclaimer and the list of assumptions. **Worked example.** For a member with a salary of KES 120,000, the employee contribution is 7.5% (KES 9,000.00) and the employer contribution is 10% (KES 12,000.00), so C = 21,000.00. With B = 0, r = 7% and 20 years (n = 240), FV is KES 10,939,459.86, of which contributions are KES 5,040,000.00 and growth is KES 5,899,459.86. Drawn down over 20 years at 6%, the monthly benefit is KES 78,373.69. These figures were computed independently of the application code with the same formulas and can serve as an independent expected value when testing the calculator.

## Security design

| Layer | Control |
|---|---|
| Identity | Password hashing; account locked for 15 minutes after 5 failed attempts; login limited to 10 attempts per minute per client address, returning HTTP 429 |
| Session | Signed token with expiry and unique identifier; logout and refresh add the old identifier to a revocation table; the user's status and roles are re-read from the database on every request, so disabling a user takes effect immediately |
| Authorisation | One permission matrix applied by decorators on every route; object-level check so a member reaches only their own records, and other members' identifiers return "not found" |
| Password policy | Strength rules in the validator; forced change for admin-created users and admin resets |
| Browser and transport | Security headers (no content sniffing, no framing, no referrer, no caching); CORS limited to configured origins |
| Secrets | Environment variables only; in production the application refuses to start with default secrets, and demo users cannot be seeded without an explicit password |
| Accountability | Audit log of sensitive actions with actor, entity, details and IP address |
| Assistant | No tools and no database access; limited input length and message rate; account data limited to the signed-in member |

: Table 5.3: Security controls

## API design

The API is versioned under `/api/v1`, uses JSON, and returns errors as a message with the standard status codes (400, 401, 403, 404, 409, 429). Money values are strings. Interactive documentation is generated at `/api/v1/docs`. Appendix D summarises the endpoints.

| Namespace | Purpose |
|---|---|
| auth | Login, current user, change password, logout, refresh |
| users | Administrator user management |
| members, employers | Records, account, transactions, contributions, missing periods |
| contributions | Record, list, verify, reject, missing list |
| calculator | Projection and history |
| benefits | Beneficiaries, claims, approval and rejection |
| interest | Preview and credit monthly interest |
| rules | Read and update pension rules |
| reports | Six report types as JSON, PDF or Excel |
| dashboard | Role-specific live figures |
| audit-logs | Read-only audit trail |
| ai | Assistant chat and history |
| health | Liveness check |

: Table 5.4: REST API namespaces

## User interface design

The interface follows a financial-services design language with a dark teal palette and a yellow accent, defined as design tokens in the Tailwind configuration and the stylesheet. A public landing page leads to the login screen; after login each role sees its own navigation, defined in one file. Dashboards show live key figures and a 12-month contribution trend chart. A menu drawer provides account actions, and an accessibility panel lets users change text size, switch to high contrast and reduce motion; these choices persist in the browser. Animations use CSS only, with no extra libraries, and respect the reduced-motion setting. No figures are hard-coded: every number on a screen comes from the API, and the currency, API address and footer text come from configuration.

## AI assistant design

Each message is classified as general, account, projection or navigation. Only the data needed for that class is prepared, and only for the signed-in member; national ID and contact details are never included. If an external model is configured, it is called from the back end through a provider interface; otherwise, or if the provider fails, a built-in knowledge base of about 35 topics answers. Questions about other people, or requests to change data, are answered with a polite refusal. Replies are labelled as general information, actual account data or a simulated estimate.

# Implementation

## Project structure

```
PMS/
  backend/   app/ (auth, models, resources, services), migrations/, tests/, Dockerfile
  frontend/  src/ (api, components, layouts, pages, store, lib, types), nginx.conf
  docs/      reports, test plan, deployment, known gaps
  docker-compose.yml, .env.example, README.md, CI workflow
```

The back end has about 4,000 lines of Python in the application and about 1,700 lines of tests. The front end has about 4,400 lines of TypeScript.

## Back-end implementation

| Module | Responsibility |
|---|---|
| `resources/*` | One namespace per area; parse and validate input; call services |
| `auth/permissions.py` | Role to permission matrix and the member object check |
| `auth/decorators.py` | Authentication and permission decorators |
| `services/ledger.py` | Pure ledger helpers: derive balance, build postings, running balance |
| `services/contribution_service.py` | Atomic verification of a contribution |
| `services/pension_calculator.py` | Projection engine in Decimal |
| `services/benefit_rules.py`, `benefits.py` | Eligibility, allocation and claim processing |
| `services/interest_calc.py`, `interest.py` | Monthly interest rules and crediting |
| `services/reporting/*` | Report builders; PDF (ReportLab) and Excel (openpyxl) renderers |
| `services/ai/*` | Classifier, knowledge base, provider interface |
| `cli.py` | Seed command: roles, rules, demo users, relative-date history |

: Table 6.1: Back-end modules

### Authentication and authorisation

Every protected route is wrapped by a decorator that validates the token, checks it against the revocation table, and reloads the user. Roles are read from the database and not from the token, so a role change or deactivation applies at once.

```python
def permission_required(permission):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user = _authenticate()
            if user.must_change_password:
                abort(403, 'You must change your password before continuing')
            if not has_permission(g.roles, permission):
                abort(403, 'You do not have permission to perform this action')
            return fn(*args, **kwargs)
        return wrapper
    return decorator
```

### The ledger

The ledger helpers are pure functions. A verified contribution produces one posting per non-zero source, and a balance is the sum of amounts.

```python
def derive_balance(amounts):
    total = ZERO
    for a in amounts:
        total += Decimal(str(a))
    return total.quantize(Decimal('0.01'))
```

### Atomic verification

Verification checks that the contribution is pending and the account active, adds the ledger rows, updates the status, writes the audit entry and commits once. Any exception rolls the whole operation back.

```python
for source, amount in contribution_postings(c.employee_amount, c.employer_amount):
    db.session.add(Transaction(account_id=c.account_id, contribution_id=c.id,
                               type='contribution', source=source, amount=amount, ...))
c.status = 'verified'
log_action('contribution_verified', 'contribution', c.id, {...}, user_id=verifier_id)
db.session.commit()
```

### Reports

Each report type has a builder that returns rows and a description of the filters. The same data is rendered as a table, a PDF or an Excel workbook, so the three formats cannot disagree. A size check prevents very large exports.

### Seed data

The seed command creates the roles, the rules, three staff users and five members. Contribution history is generated relative to today (ten months ending two months back, leaving the latest month free to record), and ledger rows are posted on the contribution date, so statements and interest always show real history.

## Front-end implementation

The application is a single-page React application. `AuthContext` holds the session and roles, and `ProtectedRoute` guards each route by role and sends users who must change their password to the change-password screen. An Axios client attaches the token and extracts error messages. Pages are grouped by role (admin, officer, auditor, member) with shared pages for members, reports, calculator, claims and audit logs. `types/api.ts` holds typed contracts for the API, so a change in a response shape is caught by the type check at build time.

Single sources of truth were used to avoid duplication: navigation in `navConfig.ts`, currency formatting in `lib/format.ts` (one `formatMoney` function and a configurable currency constant), design tokens in the stylesheet, and contribution rates in the seeded rules. Optional build settings are `VITE_API_BASE_URL`, `VITE_API_PROXY_TARGET`, `VITE_CURRENCY` and `VITE_FOOTER_NOTE`.

## Deployment configuration

`docker-compose.yml` defines a backend container and a frontend container. The backend runs the migrations, seeds once and serves with gunicorn; the frontend is built and served by nginx, which proxies `/api/` to the backend. The database file is on a named volume. The compose file requires real secrets and forces seeded users to change their password. A GitHub Actions workflow runs the tests with an 80% coverage gate, checks that migrations apply to a fresh database, type-checks and builds the front end, and audits dependencies.

## Challenges and solutions

| Challenge | Solution |
|---|---|
| SQLite only auto-increments plain integer keys | A custom type that is a big integer on other databases and an integer on SQLite |
| Demo data became stale as time passed | Seed history generated relative to today; tests derive their periods from the seed window |
| A new member showed dozens of "missing" periods | Seeded members join on the first day of the seeded history; the profile shows a short summary |
| The assistant misread "what is my current balance" | Classifier rewritten for flexible phrasing; follow-up questions inherit the previous topic; questions about others are refused |
| Fabricated figures on the landing page | Replaced with an unnumbered illustration; all figures now come from the API |
| Constants repeated in several places | Single sources for currency, rates, lock-out limits and navigation |
| Differences between team machines | Docker files, scripts, environment examples and LF line endings |
| Disabled users could keep using a valid token | User status and roles are re-read from the database on every request |

: Table 6.2: Implementation challenges and solutions


# Testing and Evaluation

## Test strategy

Testing followed the risk of each area. Pure business rules were tested directly against hand-calculated values. API behaviour was tested with a Flask test client against a temporary database. Security rules were tested as behaviours (lock-out, revocation, access to other members' data). A manual test plan covers the interface for each role, and continuous integration repeats the automated checks on every push.

| Level | Scope | Tools |
|---|---|---|
| Unit | Calculator, ledger helpers, benefit rules, interest, validators, tokens, permission matrix, assistant classifier and knowledge base, report rendering | pytest, unittest |
| API | Authentication, users, members, contributions, benefits, interest, reports, assistant | pytest with the Flask test client |
| Security | Lock-out, rate limit, token revocation, forced password change, cross-member access, headers | `test_security.py`, `test_api_auth.py`, `test_auth_core.py` |
| Financial | Known inputs against independently computed outputs, rounding, zero-rate and zero-balance edge cases | `test_pension_calculator.py`, `test_benefits_core.py` |
| Manual | Role-by-role click-through of the interface | `docs/TEST_PLAN.md` |
| Continuous integration | Tests with 80% coverage gate, fresh-database migration, front-end type check and build, dependency audit | GitHub Actions |

: Table 7.1: Test levels

## Functional test cases

The cases below are implemented as automated tests (file and test name given) or are in the manual test plan.

| ID | Test case | Expected result | Evidence |
|---|---|---|---|
| T-01 | Officer registers a member | Member created with a pension account | `test_api_members`: officer registers member with account |
| T-02 | Register a duplicate national ID | Request refused with a conflict error | `test_api_members`: duplicates blocked |
| T-03 | Invalid registration data | Field-level error messages | `test_api_members`: invalid registration returns field errors |
| T-04 | Non-officer tries to register a member | Forbidden | `test_api_members`: only officer can register |
| T-05 | Record then verify a contribution | Status becomes verified; balance rises; ledger rows created | `test_api_members`: record, verify flow updates balance |
| T-06 | Record the same period twice, or a future period | Rejected | `test_api_members`: duplicate and future period rejected |
| T-07 | Verify the same contribution twice | Second attempt refused; ledger not posted again | `test_contributions`: verify posts once |
| T-08 | Pending contribution | Does not change the balance | `test_contributions`: pending does not affect balance |
| T-09 | Negative contribution amount | Rejected by the database | `test_contributions`: negative rejected |
| T-10 | Reject without a reason; reject then resubmit | Reason required; period can be resubmitted | `test_api_members`: reject needs reason then resubmit |
| T-11 | Reject a verified contribution | Refused | `test_api_members`: verified cannot be rejected |
| T-12 | List members missing a contribution | Correct members listed for the month | `test_api_members`: missing contributions for period |
| T-13 | Calculator with zero return | Projection equals the simple sum | `test_pension_calculator`: zero return is simple sum |
| T-14 | Calculator with known inputs | Matches independently computed future value and annuity values | `test_pension_calculator`: annuity future value; standard loan table value |
| T-15 | Negative money or unreasonable rate | Rejected with an error | `test_pension_calculator`: rejects negative money; unreasonable rate |
| T-16 | Beneficiary shares above 100% | Refused; total never exceeds 100% | `test_benefits_core`: total cannot exceed 100 |
| T-17 | Split a balance between beneficiaries | Parts always sum exactly to the balance | `test_benefits_core`: parts always sum exactly |
| T-18 | Death claim with incomplete nominees, then complete | Refused, then balance split and paid | `test_api_benefits`: death claim needs complete nominees |
| T-19 | Retirement claim below retirement age | Refused; allowed at or above the age | `test_api_benefits`: retirement claim enforces age |
| T-20 | Claim while contributions are pending | Blocked | `test_api_benefits`: pending contributions block a claim |
| T-21 | Reject a claim | Reason needed; ledger untouched | `test_api_benefits`: reject needs reason |
| T-22 | Credit interest twice for the same month | Second run changes nothing | `test_api_benefits`: interest credit is idempotent |
| T-23 | Interest for an incomplete month, or by a non-admin | Refused | `test_api_benefits`: only completed months and admin only |
| T-24 | Excel report cell with formula text | Neutralised so it cannot run | `test_reporting`: formula injection neutralised |
| T-25 | PDF with special characters and many rows | Valid PDF, paginated | `test_reporting`: special characters; many rows paginate |
| T-26 | Assistant account question without data | Does not invent figures | `test_ai`: account without data does not fabricate |
| T-27 | Assistant follow-up question | Inherits previous topic | `test_ai`: follow-up inherits previous topic |
| T-28 | Dashboards and screens for each role | Load live data without errors | Manual test plan |

: Table 7.2: Functional test cases

## Security test cases

| ID | Test case | Expected result | Evidence |
|---|---|---|---|
| S-01 | Wrong password versus unknown email | Identical error, so accounts cannot be probed | `test_api_auth`: wrong password and unknown email look identical |
| S-02 | Five wrong passwords | Account locks | `test_api_auth`: account locks after five failures |
| S-03 | Rapid repeated logins from one address | HTTP 429 with a retry delay | `test_security`: login is rate limited |
| S-04 | Use a token after logout | Rejected | `test_security`: logout revokes token |
| S-05 | Refresh a token | New token works; old token revoked | `test_security`: refresh replaces token |
| S-06 | Expired, tampered, wrong-secret or garbage token | Rejected | `test_auth_core`: token tests |
| S-07 | Disabled user with a valid token | Stops working at once | `test_api_auth`: disabled user token stops working immediately |
| S-08 | Admin-created user or admin password reset | Forced to change password before using the system | `test_security`: must change password |
| S-09 | Member requests another member's data | Not found; own data only | `test_api_members`: member sees only own data |
| S-10 | Another member's beneficiaries | Private between members | `test_api_benefits`: beneficiaries are private |
| S-11 | Auditor tries to change data | Refused (read-only) | `test_auth_core`: auditor is read-only; `test_api_benefits`: auditor view only |
| S-12 | Admin tries financial changes | Refused | `test_auth_core`: admin cannot touch financial records |
| S-13 | Admin disables or demotes self | Refused | `test_api_auth`: admin cannot deactivate or demote self |
| S-14 | Sensitive actions | Written to the audit log | `test_api_auth`: sensitive actions are audited; `test_api_benefits`: claim actions are audited |
| S-15 | Response headers and secrets | Security headers present; no secret in responses | `test_security`: security headers and no secret leak |
| S-16 | National ID sent to an AI provider | Never sent | `test_ai`: national ID never sent |
| S-17 | Prompt-injection text in a question | Stays in the user turn, not the system prompt | `test_ai`: injection text stays in user turn |
| S-18 | Empty or oversized assistant message | Rejected | `test_ai`: rejects empty and oversized |

: Table 7.3: Security test cases

## Requirements traceability

| Requirement | Implemented in | Verified by |
|---|---|---|
| FR-01, FR-02 | `resources/auth.py`, `auth/*`, `rate_limit.py` | S-01 to S-08 |
| FR-03 | `resources/users.py` | S-08, S-13 |
| FR-04 to FR-06 | `resources/members.py`, `member_validation.py` | T-01 to T-04 |
| FR-07 to FR-09 | `resources/contributions.py`, `contribution_service.py` | T-05 to T-12 |
| FR-10 | `ledger.py` | T-05, T-08 |
| FR-11 | `pension_calculator.py`, `resources/calculator.py` | T-13 to T-15 |
| FR-12, FR-13 | `benefits.py`, `benefit_rules.py` | T-16 to T-21 |
| FR-14 | `interest.py`, `interest_calc.py` | T-22, T-23 |
| FR-15 | `services/reporting/*` | T-24, T-25 |
| FR-16, FR-20 | Dashboards, accessibility context | T-28 (manual) |
| FR-17, FR-18 | `resources/rules.py`, `audit.py` | S-14 |
| FR-19 | `services/ai/*` | T-26, T-27, S-16 to S-18 |

: Table 7.4: Requirements traceability

## Results and evidence

The automated suite was executed on the developer machine in an earlier run, in which 154 tests passed. The tests added in later sessions (security, benefits and interest) and the final clean-up changes (configurable currency and footer, dependency trimming, a production guard on seeding) were prepared in an environment without network access, where only compilation of the Python code could be checked. For this reason the final verification below must be run and recorded before submission; no result is claimed here until it has been run.

| Check | Command | Result |
|---|---|---|
| Back-end tests and coverage | `pytest --cov=app --cov-report=term-missing` | [record passes / failures / coverage %] |
| Migrations on a fresh database | `flask --app run db upgrade` | [record] |
| Front-end type check | `npm run typecheck` | [record] |
| Front-end production build | `npm run build` | [record] |
| Dependency audit | `npm audit --audit-level=high` | [record] |
| Manual role test plan | `docs/TEST_PLAN.md` for four roles | [record date and outcome] |

: Table 7.5: Final verification record

## Evaluation against objectives

All ten objectives in Table 1.1 are met in code. Role-based access, member and employer management, contribution recording with verification, the derived-balance ledger, the calculator, claims and interest, six report types, the assistant and the audit log are all implemented with API-backed screens for each role, and delivery files are provided. The strongest design results are that duplicate contributions and double posting are rejected by the database itself, that balances cannot drift because they are never stored, and that the assistant has no way to change data.

## Limitations of the testing

There are no automated front-end tests, so interface behaviour relies on the type check and the manual plan. The external language-model provider was tested only against a simulated network layer. No penetration test or load test was performed. The login rate limiter was tested for one process only.

# Deployment and User Guide

## Running locally

1. Back end: create a virtual environment, install `requirements-dev.txt`, copy `.env.example` to `.env`, then run `flask db upgrade`, `flask seed` and `python run.py`. The API runs on port 5000 and its documentation is at `/api/v1/docs`.
2. Front end: run `npm install` and `npm run dev`; the application is served on port 3000 and proxies `/api` to the back end.
3. On Windows, `start_backend.bat`, `run_frontend.bat` and `reset_database.bat` perform these steps.

## Running with Docker

Copy `.env.example` to `.env` at the repository root and set strong values for `SECRET_KEY`, `JWT_SECRET_KEY` and `SEED_DEMO_PASSWORD`, then run `docker compose up --build`. The application is served on port 8080. The database persists in the `pms-data` volume and can be backed up by copying the SQLite file.

## Production checklist

Replace both secrets and never use the development demo password. Serve over HTTPS and keep debug mode off. Use a single server process group because the login rate limiter is held in memory. Remember that SQLite allows one writer at a time.

## User guide by role

**Administrator.** Sign in and review the overview. Use *Users* to create accounts, change roles, disable or enable users and reset passwords. Use *Rules* to change contribution rates, retirement age, return and interest within the allowed ranges. Use *Claims* to approve or reject benefit claims, *Interest* to preview and credit a completed month, and *Audit logs* to review activity.

**Pension officer.** Use *Members* to register, search and edit members, and *Employers* to maintain employers. In *Contributions*, record a contribution for a member and month, then verify it or reject it with a reason; the *Missing* view lists members with no record for a month. Use *Calculator* for projections, *Claims* to request a retirement or death claim, and *Reports* to download PDF or Excel files.

**Auditor.** Use *Contributions*, *Claims*, *Audit logs* and *Reports* in read-only mode; the dashboard compares the verified total with the ledger total.

**Member.** The dashboard shows your balance and a retirement estimate. *Contributions* lists your payments, *Beneficiaries* lets you nominate people whose shares total 100%, *Calculator* projects your own retirement income, and *Reports* provides your statement. Use the *Assistant* for questions such as "what is my current balance" or "what is the retirement age". Open the menu to change your password or adjust text size, contrast and motion.

# Conclusions and Recommendations

## Conclusions

The project set out to build a secure, role-based pension management system whose design makes the most damaging record-keeping errors difficult. The finished system does this by combining a small number of strong ideas: balances derived from an append-only ledger; database constraints that reject duplicate contributions; an atomic verification step; a single server-side permission matrix; exact decimal arithmetic; and an assistant with no write access. Around these ideas the team delivered a complete workflow from member registration to benefit payment, with dashboards, reports, an audit trail, tests, documentation and deployment files.

The project also gave the team practical experience of software construction: layered design, version control, handling environment differences, writing testable business rules, and treating security and documentation as part of the build rather than as afterthoughts. One important lesson was that numbers should come from one source. Several defects found during development, such as stale demo dates, repeated constants and invented figures on screen, were all solved by removing duplication.

## Limitations and proposed improvements

| Limitation | Proposed improvement |
|---|---|
| A claim pays the whole balance as a lump sum; no partial withdrawals, annuity payments, tax or fees | Add further claim types and a payment schedule, with the tax and fee rules agreed with a domain expert |
| Interest is a flat configurable rate, not an investment return | Model unit prices or declared returns per period |
| Password recovery is administrator-driven | Add an email provider with expiring reset links |
| The login rate limiter is in process memory | Use a shared store so more than one server can run |
| SQLite allows one writer at a time | Move to a client-server database behind the same SQLAlchemy models |
| No front-end automated tests | Add component tests and one end-to-end scenario for record, verify and statement |
| The external AI provider is not tested live | Test with a spending limit and monitor answers |
| No bulk remittance, notifications or stored report history | Add CSV remittance import, notifications and a report archive |

: Table 9.1: Limitations and proposed improvements

## Recommendations

For anyone continuing the project, the first step is to run the verification record in Table 7.5 and fix anything it reveals. The next steps are the front-end tests, the shared rate limiter, and an email provider. Before any real use, the scheme's legal and tax rules would need to be reviewed with a qualified pensions professional, and a security review and load test would be required.

# References {.unnumbered}

Beck, K. et al. (2001) *Manifesto for Agile Software Development*. Available at: https://agilemanifesto.org (Accessed: [date]).

Fielding, R.T. (2000) *Architectural Styles and the Design of Network-based Software Architectures*. PhD dissertation. University of California, Irvine.

Fowler, M. (2002) *Patterns of Enterprise Application Architecture*. Boston: Addison-Wesley.

Jones, M., Bradley, J. and Sakimura, N. (2015) *JSON Web Token (JWT)*. RFC 7519. Internet Engineering Task Force.

OWASP Foundation (2021) *OWASP Top 10:2021*. Available at: https://owasp.org/Top10/ (Accessed: [date]).

Pallets (n.d.) *Flask documentation*. Available at: https://flask.palletsprojects.com (Accessed: [date]).

Python Software Foundation (2024) *decimal: Decimal fixed-point and floating-point arithmetic*. Available at: https://docs.python.org/3/library/decimal.html (Accessed: [date]).

React (n.d.) *React documentation*. Available at: https://react.dev (Accessed: [date]).

Republic of Kenya (1997) *Retirement Benefits Act, No. 3 of 1997*. Nairobi: Government Printer.

Sandhu, R.S., Coyne, E.J., Feinstein, H.L. and Youman, C.E. (1996) 'Role-based access control models', *IEEE Computer*, 29(2), pp. 38–47.

Sommerville, I. (2016) *Software Engineering*. 10th edn. Harlow: Pearson.

SQLAlchemy (n.d.) *SQLAlchemy documentation*. Available at: https://docs.sqlalchemy.org (Accessed: [date]).

SQLite (n.d.) *About SQLite*. Available at: https://www.sqlite.org/about.html (Accessed: [date]).

# Appendices {.unnumbered}

## Appendix A: Demonstration accounts {.unnumbered}

| Role | Email |
|---|---|
| Administrator | admin@pms.demo |
| Pension officer | officer@pms.demo |
| Auditor | auditor@pms.demo |
| Members | amina@pms.demo, brian@pms.demo, chloe@pms.demo, daniel@pms.demo, esther@pms.demo |

The password is the value of `SEED_DEMO_PASSWORD`. All names, salaries and amounts are synthetic.

## Appendix B: Environment settings {.unnumbered}

| Variable | Purpose |
|---|---|
| `SECRET_KEY`, `JWT_SECRET_KEY` | Application and token signing secrets; production refuses defaults |
| `DATABASE_URL` | Database location (SQLite file by default) |
| `CORS_ORIGINS` | Allowed browser origins |
| `SEED_DEMO_PASSWORD`, `SEED_FORCE_PASSWORD_CHANGE` | Password for seeded demo users; force change at first login |
| `LOGIN_MAX_FAILED`, `LOGIN_LOCK_MINUTES` | Lock-out threshold and duration |
| `LOGIN_RATE_MAX`, `LOGIN_RATE_WINDOW` | Login attempts per client address per window |
| `AI_PROVIDER`, `AI_API_KEY`, `AI_MODEL` | Assistant provider (`fallback` needs no key) |
| `PMS_ENV`, `FLASK_DEBUG` | Environment mode and debug flag |
| `VITE_API_BASE_URL`, `VITE_API_PROXY_TARGET` | Front-end API address and development proxy target |
| `VITE_CURRENCY`, `VITE_FOOTER_NOTE` | Displayed currency and landing-page footer text |

## Appendix C: API summary {.unnumbered}

| Method and path | Access | Purpose |
|---|---|---|
| POST /auth/login | Public | Sign in and receive a token |
| POST /auth/logout, /auth/refresh | Any user | End or renew the session |
| GET /auth/me; POST /auth/change-password | Any user | Current user; change password |
| GET, POST /users; PATCH /users/{id} | Admin | Manage users |
| GET, POST, PATCH /employers | Officer (read: auditor) | Employer records |
| GET, POST, PATCH /members | Officer (read: staff) | Member records |
| GET /members/{id}/account, /transactions, /contributions, /missing-contributions | Staff or the member | Account views |
| GET, POST /contributions | Officer (read: auditor) | List and record contributions |
| POST /contributions/{id}/verify, /reject | Officer | Verify or reject |
| POST /calculator/project; GET /calculator/history | Officer, member (own) | Projections |
| GET /rules; PATCH /rules/{key} | Any user; admin | Pension rules |
| GET /audit-logs | Admin, auditor | Audit trail |
| GET /dashboard | Any user | Role dashboard |
| GET /reports/{type} | Officer, auditor, member (own) | Reports as JSON, PDF or Excel |
| POST /ai/chat; GET /ai/conversations/{id} | Member | Assistant |
| GET, POST, PATCH, DELETE /benefits/members/{id}/beneficiaries | Member (own), officer | Beneficiaries |
| GET, POST /benefits/claims; POST .../approve, .../reject | Officer request; admin decides | Benefit claims |
| POST /interest/credit | Admin | Preview or credit monthly interest |
| GET /health | Public | Liveness check |

## Appendix D: Screenshot checklist {.unnumbered}

Insert one screenshot for each item below before submission, with a caption in the form "Figure D.n: ..." (take them after running `reset_database.bat`).

| Fig. | Screen to capture |
|---|---|
| D.1 | Landing page |
| D.2 | Login page |
| D.3 | Administrator dashboard |
| D.4 | Users page (create user) |
| D.5 | Rules page |
| D.6 | Audit log with a filter applied |
| D.7 | Officer dashboard |
| D.8 | Members page and member registration form |
| D.9 | Contributions page showing a pending record and the Verify action |
| D.10 | Calculator result with assumptions |
| D.11 | Reports page and a downloaded PDF statement |
| D.12 | Benefit claims (officer request and administrator approval) |
| D.13 | Interest page (preview result) |
| D.14 | Auditor dashboard with reconciliation totals |
| D.15 | Member dashboard |
| D.16 | Beneficiaries page |
| D.17 | Assistant conversation |
| D.18 | Accessibility panel with high contrast on |

## Appendix E: Team contribution record {.unnumbered}

| Member | Modules and tasks | Report sections |
|---|---|---|
| [Name] | [e.g. authentication, users, security] | [sections] |
| [Name] | [e.g. members, employers, contributions] | [sections] |
| [Name] | [e.g. calculator, reports, benefits] | [sections] |
| [Name] | [e.g. front end, assistant, deployment] | [sections] |
