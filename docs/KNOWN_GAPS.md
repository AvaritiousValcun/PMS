# Known gaps (honest status)

## Not yet verified (needs a machine with network access)
- Backend tests incl. new `tests/test_security.py` were written in an offline sandbox and **not executed**; earlier suite: 154 passing on the developer machine.
- Frontend `npm run typecheck`/`build` after Session 6 and the full role click-through (docs/TEST_PLAN.md).
- `npm audit` reported 4 vulnerabilities (3 moderate, 1 high); run `npm audit fix` and review.
- AI provider tested only against a fake HTTP layer, never a live model.
- Coverage against the 80% target is gated in CI but not yet measured.

## Out of scope for this release (product decisions, would change financial rules/schema)
- Bulk CSV remittance; notifications; stored report history.

## Benefits, beneficiaries and interest: scope and assumptions (Session 9)
- A claim pays the **whole balance as a lump sum** and closes the account (member becomes `retired` or `deceased`). No partial withdrawals, annuity payments, early exit, tax or fees.
- Retirement is allowed from the `normal_retirement_age` rule. A death claim needs active beneficiaries whose shares total exactly 100%; the balance is split to the cent.
- Maker-checker: an officer requests, an administrator approves. The ledger debit is written only on approval, inside one transaction. Pending contributions must be resolved first.
- Interest is credited **monthly** at `annual_interest_rate` / 12 on the balance at the start of the month (earlier interest compounds). Only completed months, active accounts, once per account and month.
- Interest is a flat configurable rate, not an investment return, and is not back-filled automatically for months before the first run.
- Email-based forgot-password (admin reset + forced change is provided instead).
- Frontend automated tests; the login limiter is per-process memory (single-server only).
