"""Builds calculator inputs from stored data. Projections are simulations and
are never written to the ledger."""
from datetime import date
from decimal import Decimal
from ..models import Contribution
from .accounts import account_summary
from .pension_calculator import project
from .projection_inputs import years_to_retirement
from .rules import get_rule

OVERRIDABLE = ('monthly_employee', 'monthly_employer', 'years_to_retirement',
               'annual_return', 'payout_years', 'annuity_rate')


def default_inputs(member, today: date = None) -> dict:
    today = today or date.today()
    acct = member.account
    latest = (Contribution.query.filter_by(account_id=acct.id, status='verified')
              .order_by(Contribution.period_start.desc()).first())
    if latest:
        ee, er = latest.employee_amount, latest.employer_amount
    elif member.monthly_salary:
        ee = member.monthly_salary * get_rule('employee_contribution_rate')
        er = member.monthly_salary * get_rule('employer_contribution_rate')
    else:
        ee = er = Decimal(0)
    return {
        'current_balance': Decimal(account_summary(acct.id)['total']),
        'monthly_employee': ee, 'monthly_employer': er,
        'years_to_retirement': years_to_retirement(member.dob, today, int(get_rule('normal_retirement_age'))),
        'annual_return': get_rule('default_annual_return'),
        'payout_years': int(get_rule('default_payout_years')),
        'annuity_rate': get_rule('annuity_rate'),
    }


def run_projection(member, overrides: dict = None, today: date = None):
    """Returns (inputs, ProjectionResult). Raises ValueError on bad overrides."""
    inputs = default_inputs(member, today)
    for k, v in (overrides or {}).items():
        if k in OVERRIDABLE and v not in (None, ''):
            inputs[k] = v
    return inputs, project(**inputs)


def result_dict(inputs: dict, r) -> dict:
    return {
        'inputs': {k: str(v) for k, v in inputs.items()},
        'results': {
            'projected_balance': str(r.projected_balance),
            'estimated_monthly_benefit': str(r.estimated_monthly_benefit),
            'total_future_contributions': str(r.total_future_contributions),
            'employee_future_contributions': str(r.employee_future_contributions),
            'employer_future_contributions': str(r.employer_future_contributions),
            'investment_growth': str(r.investment_growth)},
        'schedule': [{'year': y.year, 'balance': str(y.balance),
                      'total_contributed': str(y.total_contributed), 'growth': str(y.growth)}
                     for y in r.schedule],
        'explanation': r.explanation, 'disclaimer': r.disclaimer,
        'is_simulation': True,
    }
