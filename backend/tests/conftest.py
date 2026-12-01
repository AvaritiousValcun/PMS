import pytest
from app import create_app, db
from app.config import TestConfig

PASSWORD = 'Demo@12345'


@pytest.fixture()
def app(monkeypatch):
    monkeypatch.setenv('SEED_DEMO_PASSWORD', PASSWORD)
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        result = app.test_cli_runner().invoke(args=['seed'])
        assert result.exit_code == 0, result.output
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def login(client, email, password=PASSWORD):
    return client.post('/api/v1/auth/login', json={'email': email, 'password': password})


@pytest.fixture()
def auth(client):
    """auth('officer@pms.demo') -> headers dict"""
    def _auth(email):
        r = login(client, email)
        assert r.status_code == 200, r.get_json()
        return {'Authorization': f"Bearer {r.get_json()['access_token']}"}
    return _auth
