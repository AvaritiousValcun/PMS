"""Backend validation of member payloads (pure). Collects ALL field errors."""
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
PHONE_RE = re.compile(r'^\+?[0-9 ()\-]{7,20}$')
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z '\-.]{0,98}$")
MIN_AGE, MAX_AGE = 18, 75


class ValidationError(ValueError):
    def __init__(self, errors: dict):
        super().__init__('Validation failed')
        self.errors = errors


def _date(v):
    if isinstance(v, date):
        return v
    return datetime.strptime(str(v), '%Y-%m-%d').date()


def _age(dob: date, today: date) -> int:
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def validate_member(data: dict, today: date = None, partial: bool = False) -> dict:
    today = today or date.today()
    errors, out = {}, {}

    def has(k):
        return data.get(k) not in (None, '')

    for f in ('first_name', 'last_name'):
        if has(f):
            v = str(data[f]).strip()
            if NAME_RE.match(v):
                out[f] = v
            else:
                errors[f] = 'Letters, spaces, hyphens and apostrophes only'
        elif not partial:
            errors[f] = 'Required'

    if has('dob'):
        try:
            d = _date(data['dob'])
            if not MIN_AGE <= _age(d, today) <= MAX_AGE:
                errors['dob'] = f'Member must be {MIN_AGE}-{MAX_AGE} years old'
            else:
                out['dob'] = d
        except ValueError:
            errors['dob'] = 'Use YYYY-MM-DD'
    elif not partial:
        errors['dob'] = 'Required'

    if has('national_id'):
        v = str(data['national_id']).strip().upper()
        if re.match(r'^[A-Z0-9\-]{5,30}$', v):
            out['national_id'] = v
        else:
            errors['national_id'] = '5-30 letters, digits or hyphens'
    elif not partial:
        errors['national_id'] = 'Required'

    if has('email'):
        v = str(data['email']).strip().lower()
        if EMAIL_RE.match(v):
            out['email'] = v
        else:
            errors['email'] = 'Invalid email'
    if has('phone'):
        v = str(data['phone']).strip()
        if PHONE_RE.match(v):
            out['phone'] = v
        else:
            errors['phone'] = 'Invalid phone number'

    if has('monthly_salary'):
        try:
            s = Decimal(str(data['monthly_salary']))
            if s <= 0 or s > Decimal('100000000'):
                raise InvalidOperation
            out['monthly_salary'] = s.quantize(Decimal('0.01'))
        except InvalidOperation:
            errors['monthly_salary'] = 'Must be a positive amount'

    if has('employment_start_date'):
        try:
            d = _date(data['employment_start_date'])
            if d > today:
                errors['employment_start_date'] = 'Cannot be in the future'
            else:
                out['employment_start_date'] = d
        except ValueError:
            errors['employment_start_date'] = 'Use YYYY-MM-DD'

    if has('job_title'):
        out['job_title'] = str(data['job_title']).strip()[:120]
    if has('employer_id'):
        if isinstance(data['employer_id'], int) and data['employer_id'] > 0:
            out['employer_id'] = data['employer_id']
        else:
            errors['employer_id'] = 'Invalid employer'

    if errors:
        raise ValidationError(errors)
    return out
