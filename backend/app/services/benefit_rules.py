"""Benefit exit rules (pure, no database): eligibility, share validation, payout split."""
from datetime import date
from decimal import Decimal, ROUND_DOWN

CENT = Decimal('0.01')
HUNDRED = Decimal('100')


class BenefitError(Exception):
    def __init__(self, message, status=409):
        super().__init__(message)
        self.status = status


def age_on(dob: date, on: date) -> int:
    return on.year - dob.year - ((on.month, on.day) < (dob.month, dob.day))


def check_eligibility(claim_type, dob, retirement_age, on):
    """Raises BenefitError when a claim of this type is not allowed."""
    if claim_type not in ('retirement', 'death'):
        raise BenefitError('Claim type must be retirement or death', 400)
    if claim_type == 'retirement' and age_on(dob, on) < retirement_age:
        raise BenefitError(
            f'Retirement benefits are payable from age {retirement_age}; '
            f'the member is {age_on(dob, on)}')


def parse_share(value) -> Decimal:
    try:
        d = Decimal(str(value)).quantize(CENT)
    except Exception:
        raise BenefitError('Share must be a number', 400)
    if not d.is_finite() or d <= 0 or d > HUNDRED:
        raise BenefitError('Share must be above 0 and at most 100', 400)
    return d


def check_share_total(other_shares, new_share):
    """Active nominee shares may never exceed 100% in total."""
    total = sum((Decimal(str(s)) for s in other_shares), Decimal('0')) + new_share
    if total > HUNDRED:
        left = HUNDRED - (total - new_share)
        raise BenefitError(f'Shares cannot exceed 100% in total ({left}% still unallocated)', 400)


def allocate(amount, shares):
    """Split `amount` across [(key, percent)] to the cent. Remainder cents go to
    the earliest entries one at a time, so the parts always sum exactly."""
    amount = Decimal(str(amount)).quantize(CENT)
    shares = [(k, Decimal(str(p))) for k, p in shares]
    if sum((p for _, p in shares), Decimal('0')) != HUNDRED:
        raise BenefitError('Beneficiary shares must total exactly 100%')
    parts = [(amount * p / HUNDRED).quantize(CENT, rounding=ROUND_DOWN) for _, p in shares]
    leftover = int((amount - sum(parts, Decimal('0'))) / CENT)
    for i in range(leftover):
        parts[i % len(parts)] += CENT
    return [(k, p, a) for (k, p), a in zip(shares, parts)]
