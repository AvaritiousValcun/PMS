---
title: "Pension Management System — Presentation and Demo Guide"
subtitle: "SWE4040 A · Software Construction and Development"
---

# 1. Before you present

1. Complete the verification checklist in the Quality Report and fix any failure.
2. Run `reset_database.bat` so the demo data matches today's date.
3. Start the back end (`start_backend.bat`) and the front end (`run_frontend.bat`), or use `docker compose up --build` and open `http://localhost:8080`.
4. Keep the demo password and the five demo emails to hand (Project Report, Appendix A).
5. Open two browser profiles so you can sign in as an officer and an administrator at the same time.
6. Use the assistant in its default rule-based mode; it needs no key or network.

# 2. Suggested structure (about 15 minutes)

| Min | Slide / activity | Presenter |
|---|---|---|
| 0–1 | Title, team, problem: why spreadsheets fail for pensions | [name] |
| 1–3 | Objectives and roles (admin, officer, auditor, member) | [name] |
| 3–5 | Architecture: three tiers, layering, derived-balance ledger | [name] |
| 5–11 | **Live demo** (script below) | [names] |
| 11–13 | Security and quality: what is enforced and how it is tested | [name] |
| 13–14 | Limitations and future work | [name] |
| 14–15 | Conclusion and questions | [name] |

# 3. Live demo script

1. **Landing and sign-in** (30 s). Show the landing page, sign in as `officer@pms.demo`.
2. **Officer: register a member** (1 min). Add a member; show that a duplicate national ID is rejected.
3. **Officer: contributions** (2 min). Record a contribution for the open period; try recording it again (blocked); verify it and show the balance and ledger row appear. Reject another with a reason.
4. **Calculator** (1 min). Run a projection, point at the assumptions panel, save it to history.
5. **Reports** (30 s). Download a PDF statement and an Excel report.
6. **Administrator** (1.5 min). In the second profile: Rules (change a rate, see it audited), Audit logs (filter), Claims (approve the claim raised by the officer), Interest (preview, then credit).
7. **Auditor** (30 s). Show read-only contributions with no verify buttons.
8. **Member** (1 min). Sign in as `amina@pms.demo`: balance, contributions, statement; ask the assistant "what is my current balance" and "what is the retirement age"; show that another member's URL returns not found.
9. **Accessibility** (15 s). Open the accessibility panel; increase text size and enable high contrast.

# 4. Talking points for likely questions

| Question | Answer |
|---|---|
| Why is balance not stored? | It is the sum of the append-only ledger, so it can always be reconciled and cannot drift |
| How do you stop duplicate contributions? | A database uniqueness constraint on account and period, and one ledger posting per contribution and source |
| Can the AI change a balance? | No. It has no tools and no write path; account answers use only the signed-in member's data |
| Why SQLite, not MySQL? | No server to install, easy demonstration and deployment, adequate at this scale; documented decision, with an upgrade path |
| How are roles enforced? | In one backend permission matrix checked on every route; hidden menus are only cosmetic |
| Are projections guaranteed? | No. Every result lists its assumptions and is labelled an illustrative simulation |
| What would you do next? | Front-end tests, shared rate limiting, email recovery, a client-server database |

# 5. If something goes wrong

* **Blank data:** run `reset_database.bat` and restart the back end.
* **Cannot sign in:** the password is the value of `SEED_DEMO_PASSWORD` (development default is in the README); accounts lock for 15 minutes after 5 wrong attempts, so restart with a reset database.
* **Assistant gives a generic answer:** rephrase with the word "my" for account questions.
* **Front end cannot reach the API:** confirm the back end is on port 5000 or set `VITE_API_PROXY_TARGET`.
