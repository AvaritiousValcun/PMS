from datetime import date
from flask import request, g
from flask_restx import Namespace, Resource, abort
from .. import db
from ..models import Member, PensionCalculation
from ..auth.decorators import auth_required
from ..auth.permissions import has_permission
from ..services.audit import log_action
from ..services.projection_service import run_projection, result_dict, OVERRIDABLE
from .common import money, iso

ns = Namespace('calculator', description='Pension projections (simulations only)')


def _target_member(member_id):
    """Officers may run for any member; a member only for themself."""
    if has_permission(g.roles, 'calculations:run'):
        m = db.session.get(Member, member_id) if isinstance(member_id, int) else None
        if m is None or m.account is None:
            abort(404, 'Member not found')
        return m
    if has_permission(g.roles, 'calculations:run_self'):
        own = g.current_user.member_profile
        if own is None or (member_id is not None and member_id != own.id):
            abort(404, 'Member not found')
        return own
    abort(403, 'You do not have permission to perform this action')


@ns.route('/project')
class Project(Resource):
    method_decorators = [auth_required]

    def post(self):
        data = request.get_json(silent=True) or {}
        member = _target_member(data.get('member_id'))
        try:
            inputs, r = run_projection(member, {k: data.get(k) for k in OVERRIDABLE})
        except ValueError as e:
            abort(400, str(e))
        out = result_dict(inputs, r)
        out['member_id'] = member.id
        if data.get('save'):
            calc = PensionCalculation(
                account_id=member.account.id, created_by=g.current_user.id, as_of_date=date.today(),
                current_balance=inputs['current_balance'], monthly_employee=r.monthly_employee,
                monthly_employer=r.monthly_employer, years_to_retirement=r.years_to_retirement,
                assumed_annual_return=r.annual_return, payout_years=r.payout_years,
                projected_balance=r.projected_balance, estimated_monthly_benefit=r.estimated_monthly_benefit,
                methodology='\n'.join(r.explanation + [r.disclaimer]))
            db.session.add(calc)
            db.session.flush()
            log_action('projection_saved', 'pension_calculation', calc.id, user_id=g.current_user.id)
            db.session.commit()
            out['saved_id'] = calc.id
        return out, 200


@ns.route('/history')
class History(Resource):
    method_decorators = [auth_required]

    def get(self):
        mid = request.args.get('member_id')
        member = _target_member(int(mid) if mid and mid.isdigit() else None)
        rows = (PensionCalculation.query.filter_by(account_id=member.account.id)
                .order_by(PensionCalculation.created_at.desc()).limit(20).all())
        return [{'id': c.id, 'as_of_date': iso(c.as_of_date), 'years_to_retirement': c.years_to_retirement,
                 'assumed_annual_return': str(c.assumed_annual_return),
                 'projected_balance': money(c.projected_balance),
                 'estimated_monthly_benefit': money(c.estimated_monthly_benefit),
                 'created_at': iso(c.created_at)} for c in rows], 200
