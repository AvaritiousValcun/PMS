# Database Schema (matches `backend/app/models`)

**SQLite** (project decision; MySQL was in early planning but is not used), `DECIMAL`/`Numeric` for money. Balances are never stored: **balance = SUM(transactions.amount)**.

```
users 1--* user_roles *--1 roles
users 1--0..1 members *--0..1 employers
members 1--1 pension_accounts 1--* contributions 1--* transactions
pension_accounts 1--* transactions, pension_calculations
users 1--* audit_logs, reports, ai_conversations 1--* ai_messages
pension_rules (key/value configuration)
```

| Table | Key columns and constraints |
|---|---|
| users | email UNIQUE, password_hash, status (active/disabled/pending), last_login_at, failed_login_count, locked_until (5 failures = 15 min lock), must_change_password (BOOL, default false) |
| revoked_tokens | jti PK, expires_at (indexed), revoked_at - tokens ended by logout/refresh; expired rows are purged on the next logout |
| roles / user_roles | name (admin/officer/member/auditor); composite PK |
| employers | name, registration_number UNIQUE, status |
| members | membership_number UNIQUE, user_id UNIQUE NULL, employer_id FK, national_id UNIQUE, dob, monthly_salary, status (active/inactive/retired/deceased) |
| pension_accounts | member_id UNIQUE FK (one per member), account_number UNIQUE, status |
| contributions | account_id FK, period_start/end, employee_amount, employer_amount (CHECK >= 0), reference_code UNIQUE, status (pending/verified/rejected), recorded_by, verified_by, verified_at. **UNIQUE(account_id, period_start, period_end)** prevents duplicates |
| transactions | append-only ledger; account_id FK, contribution_id FK, type, source (employee/employer/adjustment), signed amount, reference UNIQUE. **UNIQUE(contribution_id, source)** prevents double posting |
| pension_rules | key UNIQUE, value, updated_by |
| pension_calculations | saved simulation inputs + results + methodology text |
| reports | type, generated_by, parameters_json, file_path |
| audit_logs | user_id (nullable), action, entity_type/id, details JSON, ip_address, timestamp; indexed |
| ai_conversations / ai_messages | session_id UNIQUE; message role, content, answer_type (general/account/projection/navigation/fallback) |

Migrations: `cd backend && flask db init && flask db migrate -m "initial" && flask db upgrade`
