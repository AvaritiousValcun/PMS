import re

EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


def validate_email(email) -> str:
    email = (email or '').strip().lower()
    if not EMAIL_RE.match(email) or len(email) > 255:
        raise ValueError('A valid email address is required')
    return email


def validate_password(password) -> str:
    """Min 10 chars with upper, lower and a digit."""
    if not isinstance(password, str) or len(password) < 10:
        raise ValueError('Password must be at least 10 characters')
    if not (re.search(r'[a-z]', password) and re.search(r'[A-Z]', password)
            and re.search(r'\d', password)):
        raise ValueError('Password must include upper-case, lower-case and a digit')
    return password
