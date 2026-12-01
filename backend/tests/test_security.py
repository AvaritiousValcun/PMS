from app.services.rate_limit import RateLimiter
from .conftest import login


def test_rate_limiter_window():
    rl = RateLimiter()
    assert [rl.allow('k', 3, 60, now=t)[0] for t in (0, 1, 2)] == [True] * 3
    ok, retry = rl.allow('k', 3, 60, now=3)
    assert not ok and retry > 0
    assert rl.allow('k', 3, 60, now=61)[0]          # window slid past the first hit
    assert rl.allow('other', 3, 60, now=3)[0]       # keys are independent


def test_login_is_rate_limited(app, client):
    from app.services.rate_limit import login_limiter
    login_limiter.reset()
    app.config['LOGIN_RATE_MAX'] = 3
    codes = [login(client, 'nobody@pms.demo', 'WrongPass1x').status_code for _ in range(5)]
    assert codes[:3] == [401] * 3 and codes[3:] == [429, 429]
    assert 'Retry-After' in login(client, 'admin@pms.demo').headers
    login_limiter.reset()


def test_logout_revokes_token(client, auth):
    h = auth('officer@pms.demo')
    assert client.get('/api/v1/auth/me', headers=h).status_code == 200
    assert client.post('/api/v1/auth/logout', headers=h).status_code == 200
    assert client.get('/api/v1/auth/me', headers=h).status_code == 401


def test_refresh_replaces_token(client, auth):
    h = auth('officer@pms.demo')
    r = client.post('/api/v1/auth/refresh', headers=h)
    assert r.status_code == 200
    new = {'Authorization': f"Bearer {r.get_json()['access_token']}"}
    assert client.get('/api/v1/auth/me', headers=new).status_code == 200
    assert client.get('/api/v1/auth/me', headers=h).status_code == 401      # old one revoked


def test_admin_created_user_must_change_password(client, auth):
    h = auth('admin@pms.demo')
    r = client.post('/api/v1/users', json={'email': 'new@pms.demo', 'password': 'Another1Pass',
                                           'role': 'auditor'}, headers=h)
    assert r.get_json()['must_change_password'] is True
    login_r = login(client, 'new@pms.demo', 'Another1Pass')
    assert login_r.get_json()['user']['must_change_password'] is True
    nh = {'Authorization': f"Bearer {login_r.get_json()['access_token']}"}
    assert client.get('/api/v1/audit-logs', headers=nh).status_code == 403     # blocked until changed
    assert client.post('/api/v1/auth/change-password', headers=nh,
                       json={'current_password': 'Another1Pass', 'new_password': 'Another1Pass'}).status_code == 400
    assert client.post('/api/v1/auth/change-password', headers=nh,
                       json={'current_password': 'Another1Pass', 'new_password': 'Fresh1Secret9'}).status_code == 200
    assert client.get('/api/v1/audit-logs', headers=nh).status_code == 200


def test_admin_password_reset_forces_change(client, auth):
    h = auth('admin@pms.demo')
    users = client.get('/api/v1/users', headers=h).get_json()
    uid = next(u['id'] for u in users if u['email'] == 'amina@pms.demo')
    assert client.patch(f'/api/v1/users/{uid}', json={'password': 'weak'}, headers=h).status_code == 400
    assert client.patch(f'/api/v1/users/{uid}', json={'password': 'Reset1Secret9'}, headers=h).status_code == 200
    r = login(client, 'amina@pms.demo', 'Reset1Secret9')
    assert r.get_json()['user']['must_change_password'] is True


def test_security_headers_and_no_secret_leak(client):
    r = client.get('/api/v1/health')
    assert r.headers.get('X-Content-Type-Options') == 'nosniff'
    assert r.headers.get('X-Frame-Options') == 'DENY'
    body = login(client, 'admin@pms.demo').get_data(as_text=True)
    assert 'password_hash' not in body
