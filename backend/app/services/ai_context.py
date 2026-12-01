"""Builds the assistant's context from the CURRENT member's own records only.
National ID, contact details and other members' data are deliberately excluded."""
from ..models import Contribution
from .accounts import account_summary
from .projection_service import run_projection


def build_member_context(member) -> dict:
    if member is None or member.account is None:
        return {}
    acct = member.account
    totals = account_summary(acct.id)
    recent = (Contribution.query.filter_by(account_id=acct.id)
              .order_by(Contribution.period_start.desc()).limit(5).all())
    ctx = {
        'account': {'balance': totals['total'], 'employee_total': totals['employee'],
                    'employer_total': totals['employer'], 'status': acct.status},
        'recent_contributions': [{'period': f'{c.period_start:%Y-%m}', 'total': str(c.total_amount),
                                  'status': c.status} for c in recent],
        'pending_count': Contribution.query.filter_by(account_id=acct.id, status='pending').count(),
    }
    try:
        inputs, r = run_projection(member)
        ctx['projection'] = {
            'monthly_total': str(inputs['monthly_employee'] + inputs['monthly_employer']),
            'years': inputs['years_to_retirement'], 'annual_return_pct': f"{inputs['annual_return'] * 100:.2f}",
            'projected_balance': str(r.projected_balance),
            'monthly_benefit': str(r.estimated_monthly_benefit), 'payout_years': inputs['payout_years']}
    except ValueError:
        pass
    return ctx
