from app import db
from app.models import User, AuditLog
from .conftest import login, PASSWORD


def test_login_success_returns_token_and_roles(client):
    r = login(client, 'officer@pms.demo')
    body = r.get_json()
    assert r.status_code == 200
    assert body['user']['roles'] == ['officer'] and body['access_token']


def test_member_login_includes_member_id(client):
    assert login(client, 'amina@pms.demo').get_json()['user']['member_id'] is not None


def test_wrong_password_and_unknown_email_look_identical(client):
    a = login(client, 'officer@pms.demo', 'WrongPassword1')
    b = login(client, 'nobody@pms.demo', 'WrongPassword1')
    assert a.status_code == b.status_code == 401
    assert a.get_json()['message'] == b.get_json()['message']


def test_account_locks_after_five_failures(client):
    for _ in range(5):
        assert login(client, 'auditor@pms.demo', 'WrongPassword1').status_code == 401
    assert login(client, 'auditor@pms.demo', PASSWORD).status_code == 429


def test_me_requires_token(client):
    assert client.get('/api/v1/auth/me').status_code == 401
    assert client.get('/api/v1/auth/me', headers={'Authorization': 'Bearer junk'}).status_code == 401


def test_me_returns_current_user(client, auth):
    r = client.get('/api/v1/auth/me', headers=auth('admin@pms.demo'))
    assert r.get_json()['email'] == 'admin@pms.demo'


def test_only_admin_can_list_users(client, auth):
    for email in ('officer@pms.demo', 'auditor@pms.demo', 'amina@pms.demo'):
        assert client.get('/api/v1/users', headers=auth(email)).status_code == 403, email
    assert client.get('/api/v1/users', headers=auth('admin@pms.demo')).status_code == 200


def test_disabled_user_token_stops_working_immediately(client, auth, app):
    headers = auth('officer@pms.demo')
    admin = auth('admin@pms.demo')
    uid = User.query.filter_by(email='officer@pms.demo').one().id
    assert client.patch(f'/api/v1/users/{uid}', json={'status': 'disabled'},
                        headers=admin).status_code == 200
    assert client.get('/api/v1/auth/me', headers=headers).status_code == 401
    assert login(client, 'officer@pms.demo').status_code == 403


def test_admin_creates_user_and_duplicate_rejected(client, auth):
    h = auth('admin@pms.demo')
    body = {'email': 'new.officer@pms.demo', 'password': 'Another1Pass', 'role': 'officer'}
    assert client.post('/api/v1/users', json=body, headers=h).status_code == 201
    assert client.post('/api/v1/users', json=body, headers=h).status_code == 409


def test_weak_password_and_bad_role_rejected(client, auth):
    h = auth('admin@pms.demo')
    base = {'email': 'x@pms.demo', 'password': 'Another1Pass', 'role': 'officer'}
    assert client.post('/api/v1/users', json={**base, 'password': 'weak'}, headers=h).status_code == 400
    assert client.post('/api/v1/users', json={**base, 'role': 'superuser'}, headers=h).status_code == 400


def test_admin_cannot_deactivate_or_demote_self(client, auth):
    h = auth('admin@pms.demo')
    me = client.get('/api/v1/auth/me', headers=h).get_json()['id']
    assert client.patch(f'/api/v1/users/{me}', json={'status': 'disabled'}, headers=h).status_code == 400
    assert client.patch(f'/api/v1/users/{me}', json={'role': 'member'}, headers=h).status_code == 400


def test_sensitive_actions_are_audited(client, auth):
    h = auth('admin@pms.demo')
    client.post('/api/v1/users', json={'email': 'a@pms.demo', 'password': 'Another1Pass',
                                       'role': 'auditor'}, headers=h)
    login(client, 'officer@pms.demo', 'WrongPassword1')
    actions = {a.action for a in AuditLog.query.all()}
    assert {'login', 'user_created', 'login_failed'} <= actions


def test_change_password(client, auth):
    h = auth('amina@pms.demo')
    bad = client.post('/api/v1/auth/change-password', headers=h,
                      json={'current_password': 'nope', 'new_password': 'Brand1NewPass'})
    assert bad.status_code == 400
    ok = client.post('/api/v1/auth/change-password', headers=h,
                     json={'current_password': PASSWORD, 'new_password': 'Brand1NewPass'})
    assert ok.status_code == 200
    assert login(client, 'amina@pms.demo', 'Brand1NewPass').status_code == 200
