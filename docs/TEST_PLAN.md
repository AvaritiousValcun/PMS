# Manual test plan (click-through)
Run backend and frontend (README), then sign in as each role. Tick each line.

## Everyone
- [ ] Wrong password shows an error; 5 wrong attempts lock the account; 11 rapid attempts show "Too many login attempts".
- [ ] Menu drawer -> Change password works (rejects weak, mismatched, same-as-current).
- [ ] Sign out, then press Back: protected pages bounce to login. Old token no longer works.

## Admin (admin@pms.demo)
- [ ] Overview figures load. Users: create a user -> sign in as them -> forced to Change password -> lands on their dashboard.
- [ ] Users: disable/enable, change role, reset password (target must change at next login); cannot disable/demote self.
- [ ] Rules: edit a value inside range (saved, audited); out-of-range rejected. Members is read-only. Audit logs filter.
- [ ] Admin URL `/officer/...` redirects away.

## Officer (officer@pms.demo)
- [ ] Register member (duplicate national ID -> error). Edit, deactivate, search.
- [ ] Employers: create, edit, deactivate.
- [ ] Contributions: record, verify (balance rises, ledger row), reject with reason, duplicate period blocked, missing list.
- [ ] Calculator for any member; save to history. Reports: all 6 types as table, PDF and Excel download.

## Auditor (auditor@pms.demo)
- [ ] Contributions list read-only (no verify/reject). Audit logs. Reports. No member-editing screens.

## Member (amina@pms.demo)
- [ ] Dashboard and balance; own profile; cannot open another member's URL (404).
- [ ] Contributions history; calculator (self only); statement + projection reports.
- [ ] Assistant answers (fallback mode without key) and refuses >1000 chars.

## Layout / motion
- [ ] Landing -> login -> portal transitions, MENU drawer, accessibility panel (text size, high contrast, reduce motion) persist after reload.
- [ ] Phone width (~390px): no horizontal scroll.

Record failures in docs/KNOWN_GAPS.md or an issue.
