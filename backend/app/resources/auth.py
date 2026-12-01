from datetime import datetime, timedelta
from flask import request, g, current_app
from flask_restx import Namespace, Resource, abort
from .. import db
from ..models import User
from ..auth.tokens import create_token
from ..auth.decorators import auth_required
from ..services.audit import log_action
from ..models import RevokedToken
from ..services.rate_limit import login_limiter
from ..services.validators import validate_email, validate_password

ns = Namespace('auth', description='Authentication')

def user_payload(user):
    member = user.member_profile
    return {
        'id': user.id, 'email': user.email, 'roles': user.role_names, 'status': user.status,
        'member_id': member.id if member else None,
        'full_name': member.full_name if member else None,
        'must_change_password': bool(user.must_change_password),
    }


@ns.route('/login')
class Login(Resource):
    def post(self):
        ok, retry = login_limiter.allow(f'login:{request.remote_addr}',
                                        current_app.config['LOGIN_RATE_MAX'],
                                        current_app.config['LOGIN_RATE_WINDOW'])
        if not ok:
            return {'message': 'Too many login attempts. Please wait and try again.'}, 429, {'Retry-After': str(retry)}
        data = request.get_json(silent=True) or {}
        email = (data.get('email') or '').strip().lower()
        password = data.get('password') or ''
        if not email or not password:
            abort(400, 'Email and password are required')

        user = User.query.filter_by(email=email).first()
        if user and user.locked_until and user.locked_until > datetime.utcnow():
            abort(429, 'Too many failed attempts. Try again later.')

        if not user or not user.check_password(password):
            if user:
                user.failed_login_count += 1
                if user.failed_login_count >= current_app.config['LOGIN_MAX_FAILED']:
                    user.locked_until = datetime.utcnow() + timedelta(minutes=current_app.config['LOGIN_LOCK_MINUTES'])
                    user.failed_login_count = 0
            log_action('login_failed', 'auth', user.id if user else None,
                       {'email': email}, user_id=user.id if user else None, commit=True)
            abort(401, 'Invalid email or password')      # same message for both cases

        if user.status != 'active':
            abort(403, 'This account is not active. Contact an administrator.')

        user.failed_login_count = 0
        user.locked_until = None
        user.last_login_at = datetime.utcnow()
        log_action('login', 'auth', user.id, user_id=user.id, commit=True)
        token = create_token(user.id, user.role_names, current_app.config['JWT_SECRET_KEY'],
                             current_app.config['JWT_ACCESS_TOKEN_EXPIRES'])
        return {'access_token': token, 'user': user_payload(user)}, 200


@ns.route('/me')
class Me(Resource):
    method_decorators = [auth_required]

    def get(self):
        return user_payload(g.current_user), 200


@ns.route('/change-password')
class ChangePassword(Resource):
    method_decorators = [auth_required]

    def post(self):
        data = request.get_json(silent=True) or {}
        user = g.current_user
        if not user.check_password(data.get('current_password') or ''):
            abort(400, 'Current password is incorrect')
        try:
            new_password = validate_password(data.get('new_password'))
        except ValueError as e:
            abort(400, str(e))
        if user.check_password(new_password):
            abort(400, 'New password must be different from the current one')
        user.set_password(new_password)
        user.must_change_password = False
        log_action('password_changed', 'user', user.id, user_id=user.id)
        db.session.commit()
        return {'message': 'Password updated'}, 200


def _revoke_current_token():
    claims = g.token_claims
    jti = claims.get('jti')
    if not jti:
        return
    now = datetime.utcnow()
    RevokedToken.query.filter(RevokedToken.expires_at < now).delete()      # housekeeping
    if db.session.get(RevokedToken, jti) is None:
        db.session.add(RevokedToken(jti=jti, expires_at=datetime.utcfromtimestamp(claims['exp'])))


@ns.route('/logout')
class Logout(Resource):
    method_decorators = [auth_required]

    def post(self):
        _revoke_current_token()
        log_action('logout', 'auth', g.current_user.id, user_id=g.current_user.id)
        db.session.commit()
        return {'message': 'Signed out'}, 200


@ns.route('/refresh')
class Refresh(Resource):
    """Swap a still-valid token for a fresh one; the old token stops working."""
    method_decorators = [auth_required]

    def post(self):
        user = g.current_user
        _revoke_current_token()
        db.session.commit()
        token = create_token(user.id, user.role_names, current_app.config['JWT_SECRET_KEY'],
                             current_app.config['JWT_ACCESS_TOKEN_EXPIRES'])
        return {'access_token': token, 'user': user_payload(user)}, 200
