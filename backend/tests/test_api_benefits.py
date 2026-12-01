from datetime import date, timedelta
from decimal import Decimal as D
from app import db
from app.models import Member, AuditLog

BASE = '/api/v1'


def mid(first):
    return Member.query.filter_by(first_name=first).one().id


def bal(client, h, member_id):
    return D(client.get(f'{BASE}/members/{member_id}/account', headers=h).get_json()['balance'])


def add_nominees(client, h, member_id, shares):
    for i, s in enumerate(shares):
        r = client.post(f'{BASE}/benefits/members/{member_id}/beneficiaries', headers=h,
                        json={'full_name': f'Nominee {i}', 'relationship': 'Child', 'share_percent': s})
        assert r.status_code == 201, r.get_json()


# ---------------- beneficiaries ----------------
def test_member_manages_own_beneficiaries_up_to_100_percent(client, auth):
    h, m = auth('amina@pms.demo'), mid('Amina')
    add_nominees(client, h, m, ['60', '40'])
    r = client.get(f'{BASE}/benefits/members/{m}/beneficiaries', headers=h).get_json()
    assert r['total_percent'] == '100.00' and r['complete'] is True
    over = client.post(f'{BASE}/benefits/members/{m}/beneficiaries', headers=h,
                       json={'full_name': 'X', 'relationship': 'Friend', 'share_percent': '1'})
    assert over.status_code == 400


def test_beneficiary_edit_remove_and_validation(client, auth):
    h, m = auth('amina@pms.demo'), mid('Amina')
    add_nominees(client, h, m, ['50'])
    b = client.get(f'{BASE}/benefits/members/{m}/beneficiaries', headers=h).get_json()['items'][0]
    url = f'{BASE}/benefits/members/{m}/beneficiaries/{b["id"]}'
    assert client.patch(url, headers=h, json={'share_percent': '100'}).get_json()['share_percent'] == '100.00'
    assert client.patch(url, headers=h, json={'share_percent': '150'}).status_code == 400
    assert client.post(f'{BASE}/benefits/members/{m}/beneficiaries', headers=h,
                       json={'full_name': '', 'relationship': 'Child', 'share_percent': '10'}).status_code == 400
    assert client.delete(url, headers=h).status_code == 204
    assert client.get(f'{BASE}/benefits/members/{m}/beneficiaries', headers=h).get_json()['items'] == []


def test_beneficiaries_are_private_between_members(client, auth):
    brian = mid('Brian')
    h = auth('amina@pms.demo')
    assert client.get(f'{BASE}/benefits/members/{brian}/beneficiaries', headers=h).status_code == 404
    assert client.post(f'{BASE}/benefits/members/{brian}/beneficiaries', headers=h,
                       json={'full_name': 'X', 'relationship': 'Y', 'share_percent': '10'}).status_code == 404


def test_auditor_can_view_but_not_change_beneficiaries(client, auth):
    m = mid('Amina')
    h = auth('auditor@pms.demo')
    assert client.get(f'{BASE}/benefits/members/{m}/beneficiaries', headers=h).status_code == 200
    assert client.post(f'{BASE}/benefits/members/{m}/beneficiaries', headers=h,
                       json={'full_name': 'X', 'relationship': 'Y', 'share_percent': '10'}).status_code == 403


# ---------------- claims ----------------
def test_death_claim_needs_complete_nominees_then_splits_balance(client, auth):
    off, adm, amina = auth('officer@pms.demo'), auth('admin@pms.demo'), auth('amina@pms.demo')
    m = mid('Amina')
    body = {'member_id': m, 'claim_type': 'death'}
    assert client.post(f'{BASE}/benefits/claims', json=body, headers=off).status_code == 409   # no nominees
    add_nominees(client, amina, m, ['70', '30'])
    before = bal(client, off, m)
    claim = client.post(f'{BASE}/benefits/claims', json=body, headers=off)
    assert claim.status_code == 201
    cid = claim.get_json()['id']
    assert bal(client, off, m) == before                     # requesting moves no money
    done = client.post(f'{BASE}/benefits/claims/{cid}/approve', headers=adm)
    assert done.status_code == 200, done.get_json()
    d = done.get_json()
    assert D(d['gross_amount']) == before
    assert sum(D(p['amount']) for p in d['payouts']) == before
    assert [p['share_percent'] for p in d['payouts']] == ['70.00', '30.00']
    assert bal(client, off, m) == D('0.00')
    acct = client.get(f'{BASE}/members/{m}/account', headers=off).get_json()
    assert acct['status'] == 'closed' and D(acct['benefit_total']) == -before
    assert client.get(f'{BASE}/members/{m}', headers=off).get_json()['status'] == 'deceased'
    again = client.post(f'{BASE}/benefits/claims/{cid}/approve', headers=adm)
    assert again.status_code == 409                          # cannot be paid twice


def test_retirement_claim_enforces_age_and_pays_member(client, auth, app):
    off, adm = auth('officer@pms.demo'), auth('admin@pms.demo')
    m = mid('Daniel')
    body = {'member_id': m, 'claim_type': 'retirement'}
    assert client.post(f'{BASE}/benefits/claims', json=body, headers=off).status_code == 409   # too young
    db.session.get(Member, m).dob = date(1960, 1, 1)
    db.session.commit()
    before = bal(client, off, m)
    cid = client.post(f'{BASE}/benefits/claims', json=body, headers=off).get_json()['id']
    d = client.post(f'{BASE}/benefits/claims/{cid}/approve', headers=adm).get_json()
    assert len(d['payouts']) == 1 and D(d['payouts'][0]['amount']) == before
    assert client.get(f'{BASE}/members/{m}', headers=off).get_json()['status'] == 'retired'


def test_closed_account_blocks_new_contributions(client, auth):
    off, adm, amina = auth('officer@pms.demo'), auth('admin@pms.demo'), auth('amina@pms.demo')
    m = mid('Amina')
    add_nominees(client, amina, m, ['100'])
    cid = client.post(f'{BASE}/benefits/claims', json={'member_id': m, 'claim_type': 'death'},
                      headers=off).get_json()['id']
    client.post(f'{BASE}/benefits/claims/{cid}/approve', headers=adm)
    today = date.today()
    r = client.post(f'{BASE}/contributions', headers=off,
                    json={'member_id': m, 'year': today.year, 'month': today.month})
    assert r.status_code == 409


def test_pending_contributions_block_a_claim(client, auth):
    off = auth('officer@pms.demo')
    m = mid('Chloe')                       # seed leaves one of Chloe's contributions pending
    add_nominees(client, auth('chloe@pms.demo'), m, ['100'])
    r = client.post(f'{BASE}/benefits/claims', json={'member_id': m, 'claim_type': 'death'}, headers=off)
    assert r.status_code == 409 and 'pending' in r.get_json()['message'].lower()


def test_one_pending_claim_per_account(client, auth):
    off, m = auth('officer@pms.demo'), mid('Amina')
    add_nominees(client, auth('amina@pms.demo'), m, ['100'])
    body = {'member_id': m, 'claim_type': 'death'}
    assert client.post(f'{BASE}/benefits/claims', json=body, headers=off).status_code == 201
    assert client.post(f'{BASE}/benefits/claims', json=body, headers=off).status_code == 409


def test_reject_needs_reason_and_leaves_ledger_untouched(client, auth):
    off, adm, m = auth('officer@pms.demo'), auth('admin@pms.demo'), mid('Amina')
    add_nominees(client, auth('amina@pms.demo'), m, ['100'])
    before = bal(client, off, m)
    cid = client.post(f'{BASE}/benefits/claims', json={'member_id': m, 'claim_type': 'death'},
                      headers=off).get_json()['id']
    assert client.post(f'{BASE}/benefits/claims/{cid}/reject', json={}, headers=adm).status_code == 400
    r = client.post(f'{BASE}/benefits/claims/{cid}/reject', json={'reason': 'Documents missing'}, headers=adm)
    assert r.status_code == 200 and r.get_json()['status'] == 'rejected'
    assert bal(client, off, m) == before
    acct = client.get(f'{BASE}/members/{m}/account', headers=off).get_json()
    assert acct['status'] == 'active'


def test_claim_permissions(client, auth):
    m = mid('Amina')
    body = {'member_id': m, 'claim_type': 'death'}
    assert client.post(f'{BASE}/benefits/claims', json=body, headers=auth('admin@pms.demo')).status_code == 403
    assert client.post(f'{BASE}/benefits/claims', json=body, headers=auth('amina@pms.demo')).status_code == 403
    assert client.get(f'{BASE}/benefits/claims', headers=auth('amina@pms.demo')).status_code == 403
    for e in ('officer@pms.demo', 'auditor@pms.demo', 'admin@pms.demo'):
        assert client.get(f'{BASE}/benefits/claims', headers=auth(e)).status_code == 200
    assert client.post(f'{BASE}/benefits/claims/1/approve', headers=auth('officer@pms.demo')).status_code == 403
    assert client.post(f'{BASE}/benefits/claims/1/approve', headers=auth('auditor@pms.demo')).status_code == 403


def test_claim_actions_are_audited(client, auth):
    off, adm, m = auth('officer@pms.demo'), auth('admin@pms.demo'), mid('Amina')
    add_nominees(client, auth('amina@pms.demo'), m, ['100'])
    cid = client.post(f'{BASE}/benefits/claims', json={'member_id': m, 'claim_type': 'death'},
                      headers=off).get_json()['id']
    client.post(f'{BASE}/benefits/claims/{cid}/approve', headers=adm)
    actions = {a.action for a in AuditLog.query.all()}
    assert {'beneficiary_added', 'benefit_claim_requested', 'benefit_claim_approved'} <= actions


# ---------------- interest ----------------
def _last_month(today=None):
    today = today or date.today()
    first = today.replace(day=1)
    prev = first - timedelta(days=1)
    return prev.year, prev.month


def test_interest_credit_is_idempotent_and_raises_balance(client, auth):
    adm, off, m = auth('admin@pms.demo'), auth('officer@pms.demo'), mid('Amina')
    y, mo = _last_month()
    before = bal(client, off, m)                               # 210,000.00 posted before last month
    preview = client.post(f'{BASE}/interest/credit', json={'year': y, 'month': mo, 'dry_run': True}, headers=adm)
    assert preview.status_code == 200 and preview.get_json()['dry_run'] is True
    assert bal(client, off, m) == before                      # a preview posts nothing
    first = client.post(f'{BASE}/interest/credit', json={'year': y, 'month': mo}, headers=adm).get_json()
    # independently calculated at 8% a year: 1400.00 + 2158.33 + 997.50 + 2800.00 + 1750.00
    assert first['accounts'] == 5 and D(first['total']) == D('9105.83')
    assert bal(client, off, m) == before + D('1400.00')       # 210000 x 8% / 12
    second = client.post(f'{BASE}/interest/credit', json={'year': y, 'month': mo}, headers=adm).get_json()
    assert second['accounts'] == 0 and second['already_credited'] == 5
    assert bal(client, off, m) == before + D('1400.00')       # running it twice never pays twice


def test_interest_shows_on_statement_and_audit_trail(client, auth):
    y, mo = _last_month()
    client.post(f'{BASE}/interest/credit', json={'year': y, 'month': mo}, headers=auth('admin@pms.demo'))
    s = client.get(f'{BASE}/reports/statement', headers=auth('amina@pms.demo')).get_json()
    assert ('Interest credited (KES)', '1,400.00') in [tuple(x) for x in s['summary']]
    assert s['rows'][-1]['source'] == 'interest'
    assert 'interest_credited' in {a.action for a in AuditLog.query.all()}


def test_interest_only_for_completed_months_and_admin_only(client, auth):
    today = date.today()
    adm = auth('admin@pms.demo')
    assert client.post(f'{BASE}/interest/credit', json={'year': today.year, 'month': today.month},
                       headers=adm).status_code == 400
    assert client.post(f'{BASE}/interest/credit', json={'year': 1999, 'month': 1}, headers=adm).status_code == 400
    y, mo = _last_month()
    for e in ('officer@pms.demo', 'auditor@pms.demo', 'amina@pms.demo'):
        assert client.post(f'{BASE}/interest/credit', json={'year': y, 'month': mo},
                           headers=auth(e)).status_code == 403


def test_interest_skips_closed_accounts(client, auth):
    adm, m = auth('admin@pms.demo'), mid('Amina')
    db.session.get(Member, m).account.status = 'closed'
    db.session.commit()
    y, mo = _last_month()
    r = client.post(f'{BASE}/interest/credit', json={'year': y, 'month': mo}, headers=adm).get_json()
    assert r['accounts'] == 4
