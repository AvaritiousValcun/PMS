from datetime import date, timedelta
from decimal import Decimal
from app import db
from app.models import Member, AuditLog, Contribution
from app.services.periods import seed_window

NEW = {'first_name': 'Grace', 'last_name': 'Kamau', 'dob': '1985-04-12',
       'national_id': 'KE-99001', 'monthly_salary': '100000', 'email': 'grace@example.com'}


def register(client, h, **over):
    return client.post('/api/v1/members', json={**NEW, **over}, headers=h)


def test_officer_registers_member_with_account(client, auth):
    r = register(client, auth('officer@pms.demo'))
    body = r.get_json()
    assert r.status_code == 201
    assert body['membership_number'].startswith('M-') and body['account_number'].startswith('PA-')
    assert AuditLog.query.filter_by(action='member_registered').count() == 1


def test_only_officer_can_register(client, auth):
    for email in ('admin@pms.demo', 'auditor@pms.demo', 'amina@pms.demo'):
        assert register(client, auth(email)).status_code == 403, email


def test_duplicates_blocked(client, auth):
    h = auth('officer@pms.demo')
    assert register(client, h).status_code == 201
    assert register(client, h, first_name='Other').status_code == 409          # same national id
    assert register(client, h, national_id='KE-77777').status_code == 409      # same name + dob


def test_invalid_registration_returns_field_errors(client, auth):
    r = register(client, auth('officer@pms.demo'), dob='2015-01-01', monthly_salary='-1')
    assert r.status_code == 400
    assert {'dob', 'monthly_salary'} <= set(r.get_json()['errors'])


def test_search_and_filter(client, auth):
    h = auth('officer@pms.demo')
    r = client.get('/api/v1/members?q=amina', headers=h).get_json()
    assert r['total'] == 1 and r['items'][0]['first_name'] == 'Amina'
    assert client.get('/api/v1/members?status=retired', headers=h).get_json()['total'] == 0


def test_member_sees_only_own_data(client, auth):
    h = auth('amina@pms.demo')
    me = client.get('/api/v1/members/me', headers=h).get_json()
    other = Member.query.filter_by(first_name='Brian').one().id
    assert client.get(f"/api/v1/members/{me['id']}/account", headers=h).status_code == 200
    for path in ('', '/account', '/transactions', '/contributions', '/missing-contributions'):
        assert client.get(f'/api/v1/members/{other}{path}', headers=h).status_code == 404, path
    assert client.get('/api/v1/members', headers=h).status_code == 403


def test_staff_can_view_any_member_account(client, auth):
    mid = Member.query.filter_by(first_name='Brian').one().id
    for email in ('officer@pms.demo', 'auditor@pms.demo', 'admin@pms.demo'):
        assert client.get(f'/api/v1/members/{mid}/account', headers=auth(email)).status_code == 200


def test_account_balance_comes_from_ledger(client, auth):
    mid = Member.query.filter_by(first_name='Amina').one().id
    a = client.get(f'/api/v1/members/{mid}/account', headers=auth('officer@pms.demo')).get_json()
    assert (a['balance'], a['employee_total'], a['employer_total']) == \
        ('210000.00', '90000.00', '120000.00')


def test_record_verify_flow_updates_balance(client, auth):
    off = auth('officer@pms.demo')
    m = register(client, off).get_json()
    t = date.today()
    r = client.post('/api/v1/contributions', headers=off,
                    json={'member_id': m['id'], 'year': t.year, 'month': t.month})
    c = r.get_json()
    assert r.status_code == 201 and c['status'] == 'pending'
    assert (c['employee_amount'], c['employer_amount']) == ('7500.00', '10000.00')   # from rules
    bal = lambda: client.get(f"/api/v1/members/{m['id']}/account", headers=off).get_json()['balance']
    assert bal() == '0.00'                                  # pending does not count
    assert client.post(f"/api/v1/contributions/{c['id']}/verify", headers=off).status_code == 200
    assert bal() == '17500.00'
    assert client.post(f"/api/v1/contributions/{c['id']}/verify", headers=off).status_code == 409
    assert bal() == '17500.00'                              # no double posting


def test_duplicate_period_and_future_period_rejected(client, auth):
    off = auth('officer@pms.demo')
    m = register(client, off).get_json()
    t = date.today()
    body = {'member_id': m['id'], 'year': t.year, 'month': t.month}
    assert client.post('/api/v1/contributions', json=body, headers=off).status_code == 201
    assert client.post('/api/v1/contributions', json=body, headers=off).status_code == 409
    future = {'member_id': m['id'], 'year': t.year + 1, 'month': 1}
    assert client.post('/api/v1/contributions', json=future, headers=off).status_code == 400


def test_bad_amounts_rejected(client, auth):
    off = auth('officer@pms.demo')
    m = register(client, off).get_json()
    t = date.today()
    for amounts in ({'employee_amount': '-5'}, {'employee_amount': 'abc'},
                    {'employee_amount': '0', 'employer_amount': '0'}):
        r = client.post('/api/v1/contributions', headers=off,
                        json={'member_id': m['id'], 'year': t.year, 'month': t.month, **amounts})
        assert r.status_code == 400, amounts


def test_only_officer_can_record_or_verify(client, auth):
    mid = Member.query.filter_by(first_name='Chloe').one().id
    pending = Contribution.query.filter_by(status='pending').one()
    for email in ('admin@pms.demo', 'auditor@pms.demo', 'chloe@pms.demo'):
        h = auth(email)
        assert client.post('/api/v1/contributions', headers=h,
                           json={'member_id': mid, 'year': 2026, 'month': 11}).status_code == 403
        assert client.post(f'/api/v1/contributions/{pending.id}/verify', headers=h).status_code == 403
        assert client.post(f'/api/v1/contributions/{pending.id}/reject', headers=h,
                           json={'reason': 'x'}).status_code == 403


def test_reject_needs_reason_then_resubmit(client, auth):
    off = auth('officer@pms.demo')
    pending = Contribution.query.filter_by(status='pending').one()
    url = f'/api/v1/contributions/{pending.id}/reject'
    assert client.post(url, headers=off, json={}).status_code == 400
    assert client.post(url, headers=off, json={'reason': 'Amount mismatch'}).status_code == 200
    again = client.post('/api/v1/contributions', headers=off, json={
        'member_id': pending.account.member_id, 'year': pending.period_start.year,
        'month': pending.period_start.month, 'employee_amount': '100', 'employer_amount': '150'})
    assert again.status_code == 201 and again.get_json()['status'] == 'pending'
    assert again.get_json()['id'] == pending.id


def test_verified_contribution_cannot_be_rejected(client, auth):
    off = auth('officer@pms.demo')
    verified = Contribution.query.filter_by(status='verified').first()
    r = client.post(f'/api/v1/contributions/{verified.id}/reject', headers=off, json={'reason': 'oops'})
    assert r.status_code == 409


def test_auditor_can_read_contributions_but_member_cannot(client, auth):
    assert client.get('/api/v1/contributions', headers=auth('auditor@pms.demo')).status_code == 200
    assert client.get('/api/v1/contributions', headers=auth('amina@pms.demo')).status_code == 403


def _prev_month(t):
    first = t.replace(day=1)
    prev = first - timedelta(days=1)
    return prev.year, prev.month


def test_missing_contributions_for_period(client, auth):
    off = auth('officer@pms.demo')
    py, pm = _prev_month(date.today())
    last_y, last_m = seed_window(date.today())[-1]
    prev = client.get(f'/api/v1/contributions/missing?year={py}&month={pm}', headers=off).get_json()
    assert prev['total'] == 5                                # history ends two months back
    last = client.get(f'/api/v1/contributions/missing?year={last_y}&month={last_m}', headers=off).get_json()
    assert last['total'] == 0                                # Chloe's last month is pending, not missing
    assert client.get('/api/v1/contributions/missing?year=2026&month=13', headers=off).status_code == 400


def test_member_missing_months(client, auth):
    mid = Member.query.filter_by(first_name='Amina').one().id
    today = date.today()
    (fy, fm), py_pm = seed_window(today)[0], _prev_month(today)
    r = client.get(f'/api/v1/members/{mid}/missing-contributions?from={fy}-{fm:02d}&to={today:%Y-%m}',
                   headers=auth('officer@pms.demo')).get_json()
    assert r['missing'] == [f'{py_pm[0]}-{py_pm[1]:02d}', f'{today:%Y-%m}']


def test_employer_crud_permissions(client, auth):
    off, aud = auth('officer@pms.demo'), auth('auditor@pms.demo')
    assert client.post('/api/v1/employers', json={'name': 'Acme Ltd'}, headers=off).status_code == 201
    assert client.post('/api/v1/employers', json={'name': 'X'}, headers=aud).status_code == 403
    assert client.post('/api/v1/employers', json={}, headers=off).status_code == 400
    assert client.get('/api/v1/employers', headers=aud).status_code == 200
    assert client.get('/api/v1/employers', headers=auth('amina@pms.demo')).status_code == 403
