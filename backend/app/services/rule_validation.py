"""Validation of configurable pension rules (pure)."""
from decimal import Decimal, InvalidOperation

# key: (kind, minimum, maximum)
RULE_SPECS = {
    'employee_contribution_rate': ('rate', Decimal('0'), Decimal('0.5')),
    'employer_contribution_rate': ('rate', Decimal('0'), Decimal('0.5')),
    'normal_retirement_age': ('int', 45, 75),
    'default_annual_return': ('rate', Decimal('0'), Decimal('0.20')),
    'annuity_rate': ('rate', Decimal('0'), Decimal('0.20')),
    'default_payout_years': ('int', 1, 50),
    'annual_interest_rate': ('rate', Decimal('0'), Decimal('0.20')),
}


def validate_rule(key: str, value) -> str:
    if key not in RULE_SPECS:
        raise ValueError(f'Unknown rule: {key}')
    kind, lo, hi = RULE_SPECS[key]
    try:
        d = Decimal(str(value).strip())
    except InvalidOperation:
        raise ValueError('Value must be a number')
    if not d.is_finite() or not Decimal(lo) <= d <= Decimal(hi):
        raise ValueError(f'Value must be between {lo} and {hi}')
    if kind == 'int':
        if d != d.to_integral_value():
            raise ValueError('Value must be a whole number')
        return str(int(d))
    return str(d.normalize() if d != 0 else Decimal('0'))
