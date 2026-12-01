from decimal import Decimal
from ..models import PensionRule

DEFAULTS = {
    'employee_contribution_rate': '0.075', 'employer_contribution_rate': '0.100',
    'normal_retirement_age': '60', 'default_annual_return': '0.07',
    'annuity_rate': '0.06', 'default_payout_years': '20',
    'annual_interest_rate': '0.08',
}


def get_rule(key: str) -> Decimal:
    row = PensionRule.query.filter_by(key=key).first()
    return Decimal(row.value if row else DEFAULTS[key])
