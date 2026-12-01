from functools import wraps
from flask import g, request, current_app
from flask_restx import abort
from .. import db
from ..models import User, RevokedToken
from .tokens import decode_token, TokenError
from .permissions import has_permission


def _authenticate():
    header = request.headers.get('Authorization', '')
    if not header.startswith('Bearer '):
        abort(401, 'Authentication required')
    try:
        claims = decode_token(header[7:], current_app.config['JWT_SECRET_KEY'])
    except TokenError as e:
        abort(401, str(e))
    if claims.get('jti') and db.session.get(RevokedToken, claims['jti']) is not None:
        abort(401, 'Session has ended. Please sign in again.')
    user = db.session.get(User, int(claims['sub']))
    # re-checked on every request so deactivating a user takes effect immediately
    if user is None or user.status != 'active':
        abort(401, 'Account is not active')
    g.current_user = user
    g.token_claims = claims
    g.roles = user.role_names          # roles come from the DB, not the token
    return user


def auth_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        _authenticate()
        return fn(*args, **kwargs)
    return wrapper


def permission_required(permission):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user = _authenticate()
            if user.must_change_password:
                abort(403, 'You must change your password before continuing')
            if not has_permission(g.roles, permission):
                abort(403, 'You do not have permission to perform this action')
            return fn(*args, **kwargs)
        return wrapper
    return decorator
