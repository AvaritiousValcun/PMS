"""JWT creation/validation (pure PyJWT, no Flask)."""
import time
import uuid
import jwt


class TokenError(Exception):
    pass


def create_token(user_id: int, roles: list, secret: str, expires_in: int = 3600, now=None) -> str:
    now = int(now if now is not None else time.time())
    payload = {'sub': str(user_id), 'roles': list(roles), 'iat': now, 'exp': now + expires_in,
               'jti': uuid.uuid4().hex}
    return jwt.encode(payload, secret, algorithm='HS256')


def decode_token(token: str, secret: str) -> dict:
    try:
        return jwt.decode(token, secret, algorithms=['HS256'], options={'require': ['exp', 'sub']})
    except jwt.ExpiredSignatureError:
        raise TokenError('Token has expired')
    except jwt.InvalidTokenError:
        raise TokenError('Invalid token')
