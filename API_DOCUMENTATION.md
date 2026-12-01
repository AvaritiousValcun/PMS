# API Documentation

Base URL: `/api/v1`. JSON in/out. Protected routes need `Authorization: Bearer <token>`.
Errors: `{"message": "..."}` with 400 validation, 401 unauthenticated, 403 forbidden,
404 not found, 409 conflict, 429 locked out.

| Method | Path | Access | Purpose |
|---|---|---|---|
| - | rate limit | all | `POST /auth/login` is limited per client IP (default 10/min, `LOGIN_RATE_MAX`/`LOGIN_RATE_WINDOW`) -> `429` + `Retry-After`. Users with `must_change_password` get `403` on every endpoint except `/auth/*` until they change it |
| GET | /health | public | Liveness check |
| POST | /auth/login | public | `{email, password}` -> `{access_token, user}` |
| POST | /auth/refresh | any user | Swaps the current token for a fresh one; the old token is revoked |
| POST | /auth/logout | any user | Revokes the current token server-side |
| GET | /auth/me | any user | Current user, roles, linked member id |
| POST | /auth/change-password | any user | `{current_password, new_password}`; new must differ from current; clears `must_change_password` |
| GET | /users | admin | List users |
| POST | /users | admin | `{email, password, role, member_id?}` |
| PATCH | /users/{id} | admin | `{status?, role?, password?}`; cannot change own status/role. Setting `password` is an admin reset and forces a change at next login |

| GET | /employers, /employers/{id} | officer, auditor, admin* | List (`?q=`) / view. *admin has no employer access |
| POST/PATCH | /employers, /employers/{id} | officer | Create / update |
| GET | /members | officer, auditor, admin | Search `?q=` (name, membership no., national ID), `?status=`, `?employer_id=`, `?page=&per_page=` |
| POST | /members | officer | Register member; creates pension account; 409 on duplicate national ID or name+DOB |
| GET | /members/me | member | Own profile |
| GET | /members/{id} | staff, or the member themself | Profile (other members' IDs return 404) |
| PATCH | /members/{id} | officer | Update details / status |
| GET | /members/{id}/account | staff or self | Balance and employee/employer totals, derived from the ledger |
| GET | /members/{id}/transactions | staff or self | Ledger history, `?from=&to=` |
| GET | /members/{id}/contributions | staff or self | `?status=&year=` |
| GET | /members/{id}/missing-contributions | staff or self | `?from=YYYY-MM&to=YYYY-MM` |
| GET | /contributions | officer, auditor | `?status=&member_id=&employer_id=&year=&month=` |
| POST | /contributions | officer | `{member_id, year, month, employee_amount?, employer_amount?}`; amounts default from salary x rules; creates a *pending* record |
| POST | /contributions/{id}/verify | officer | Posts to the ledger atomically; 409 if already processed |
| POST | /contributions/{id}/reject | officer | `{reason}`; pending only; a rejected period can be re-submitted |
| GET | /contributions/missing | officer, auditor | `?year=&month=` active members with no record for that month |

| POST | /calculator/project | officer (any member via `member_id`), member (self) | Overrides: `monthly_employee, monthly_employer, years_to_retirement, annual_return, payout_years, annuity_rate`; `save: true` stores it. Returns results, yearly schedule, explanation, disclaimer. Never touches the ledger |
| GET | /calculator/history | same | Last 20 saved projections |
| GET | /rules | any user | The 6 configurable rules with allowed ranges |
| PATCH | /rules/{key} | admin | `{value}`; validated; old/new value audited |
| GET | /audit-logs | admin, auditor | `?action=&entity_type=&user_id=&from=&to=&page=`; `/audit-logs/actions` lists filter values |
| GET | /dashboard | any user | Returns the dashboard for the caller's role (live DB figures) |
| GET | /reports/{type} | officer, auditor (`statement`/`projection` also member, own data only) | Types: `members, contributions, employer-contributions, monthly-summary, statement, projection`. Filters: `from, to, member_id, employer_id, year, month, status`. `format=json|pdf|xlsx` |
| POST | /ai/chat | member | `{message, session_id?}` -> `{reply, answer_type, label, provider, session_id}`. 1000-char limit, 30 msgs/hour |
| GET | /ai/conversations/{session_id} | member (own only) | Conversation history |

## Benefits, beneficiaries and interest
| Method | Path | Who | Purpose |
|---|---|---|---|
| GET | /benefits/members/{id}/beneficiaries | member (own), staff | Active nominees, `total_percent`, `complete` |
| POST | /benefits/members/{id}/beneficiaries | member (own), officer | Add nominee (`full_name`, `relationship`, `share_percent`, optional `dob`, `phone`); total share <= 100 |
| PATCH / DELETE | /benefits/members/{id}/beneficiaries/{bid} | member (own), officer | Edit or remove (soft delete, kept for audit) |
| GET | /benefits/members/{id}/claims | member (own), staff | Claims for one member |
| GET | /benefits/claims | officer, auditor, admin | Paginated claims (`?status=`) |
| POST | /benefits/claims | officer | Request a `retirement` or `death` claim for `member_id` |
| POST | /benefits/claims/{id}/approve | admin | Pay full balance, close account (not the requester) |
| POST | /benefits/claims/{id}/reject | admin | Reject with `reason` |
| POST | /interest/credit | admin | `{year, month, dry_run?}` credits a completed month; idempotent |

Ledger rows now also use `type=interest`/`source=interest` (credit) and `type=withdrawal`/`source=benefit` (debit on approval).
Rule `annual_interest_rate` (0-0.20) is editable under Rules.

Validation errors return `{"message": "Validation failed", "errors": {"field": "reason"}}`.
Money values are strings (exact decimals). Currency shown in reports/assistant is KES.

## AI assistant design
- `AI_PROVIDER=fallback` (default) needs no key. `anthropic` uses `AI_API_KEY` and `AI_MODEL` from the
  environment, called only from the backend. Add providers by subclassing `Provider`.
- The assistant has no tools and no database access, so it cannot move money or change a balance.
- Each question is classified (general / account / projection / navigation). Only the data that type
  needs is sent to a provider; national ID and contact details are never included.
- If the provider is down or errors, the built-in fallback answers instead. It never invents figures.
- Replies are labelled as general information, actual account data, or a simulated estimate.

Interactive docs at `/api/v1/docs`.
