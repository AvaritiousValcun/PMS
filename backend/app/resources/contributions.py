from datetime import date
from decimal import Decimal, InvalidOperation
from flask import request, g
from flask_restx import Namespace, Resource, abort
from sqlalchemy import func
from .. import db
from ..models import Contribution, Member
from ..auth.decorators import permission_required
from ..services.audit import log_action
from ..services.contribution_service import verify_contribution, ContributionError
from ..services.identifiers import contribution_reference
from ..services.periods import month_bounds
from ..services.rules import get_rule
from .common import paginate, contribution_dict

ns = Namespace('contributions', description='Contribution recording and verification')
MAX_AMOUNT = Decimal('100000000')


def _amount(data, key, default):
    raw = data.get(key)
    if raw in (None, ''):
        return default
    try:
        v = Decimal(str(raw)).quantize(Decimal('0.01'))
    except InvalidOperation:
        abort(400, 'Validation failed', errors={key: 'Must be a number'})
    if v < 0 or v > MAX_AMOUNT:
        abort(400, 'Validation failed', errors={key: 'Must be between 0 and 100,000,000'})
    return v


@ns.route('')
class ContributionList(Resource):
    @permission_required('contributions:read')
    def get(self):
        q = Contribution.query
        a = request.args
        if a.get('status') in ('pending', 'verified', 'rejected'):
            q = q.filter(Contribution.status == a['status'])
        if a.get('member_id', '').isdigit():
            q = q.join(Contribution.account).filter_by(member_id=int(a['member_id']))
        if a.get('employer_id', '').isdigit():
            q = q.filter(Contribution.employer_id == int(a['employer_id']))
        if a.get('year', '').isdigit():
            q = q.filter(func.extract('year', Contribution.period_start) == int(a['year']))
        if a.get('month', '').isdigit():
            q = q.filter(func.extract('month', Contribution.period_start) == int(a['month']))
        return paginate(q.order_by(Contribution.period_start.desc(), Contribution.id.desc()),
                        contribution_dict), 200

    @permission_required('contributions:write')
    def post(self):
        data = request.get_json(silent=True) or {}
        member = db.session.get(Member, data.get('member_id')) if isinstance(
            data.get('member_id'), int) else None
        if member is None or member.account is None:
            abort(400, 'Validation failed', errors={'member_id': 'Member not found'})
        if member.status != 'active' or member.account.status != 'active':
            abort(409, 'Contributions can only be recorded for active members and accounts')
        try:
            start, end = month_bounds(data.get('year'), data.get('month'))
        except ValueError as e:
            abort(400, 'Validation failed', errors={'period': str(e)})
        if start > date.today().replace(day=1):
            abort(400, 'Validation failed', errors={'period': 'Cannot record a future period'})

        default_ee = default_er = None
        if member.monthly_salary:
            default_ee = (member.monthly_salary * get_rule('employee_contribution_rate')).quantize(Decimal('0.01'))
            default_er = (member.monthly_salary * get_rule('employer_contribution_rate')).quantize(Decimal('0.01'))
        ee = _amount(data, 'employee_amount', default_ee)
        er = _amount(data, 'employer_amount', default_er)
        if ee is None or er is None:
            abort(400, 'Validation failed',
                  errors={'amount': 'Member has no salary on file; enter both amounts'})
        if ee == 0 and er == 0:
            abort(400, 'Validation failed', errors={'amount': 'A contribution must be above zero'})

        acct = member.account
        existing = Contribution.query.filter_by(
            account_id=acct.id, period_start=start, period_end=end).first()
        if existing and existing.status != 'rejected':
            abort(409, f'A {existing.status} contribution already exists for this period')

        if existing:     # resubmission of a rejected record
            c = existing
            c.employee_amount, c.employer_amount = ee, er
            c.status, c.rejection_reason = 'pending', None
            c.recorded_by, c.contribution_date = g.current_user.id, date.today()
            action = 'contribution_resubmitted'
        else:
            c = Contribution(account_id=acct.id, employer_id=member.employer_id,
                             contribution_date=date.today(), period_start=start, period_end=end,
                             employee_amount=ee, employer_amount=er, status='pending',
                             reference_code=contribution_reference(acct.id, start.year, start.month),
                             recorded_by=g.current_user.id)
            db.session.add(c)
            action = 'contribution_recorded'
        db.session.flush()
        log_action(action, 'contribution', c.id,
                   {'reference': c.reference_code, 'employee': str(ee), 'employer': str(er)},
                   user_id=g.current_user.id)
        db.session.commit()
        return contribution_dict(c), 201


@ns.route('/<int:contribution_id>/verify')
class Verify(Resource):
    @permission_required('contributions:verify')
    def post(self, contribution_id):
        try:
            c = verify_contribution(contribution_id, g.current_user.id)
        except ContributionError as e:
            abort(409 if 'already' in str(e) or 'not active' in str(e) else 404, str(e))
        return contribution_dict(c), 200


@ns.route('/<int:contribution_id>/reject')
class Reject(Resource):
    @permission_required('contributions:verify')
    def post(self, contribution_id):
        reason = ((request.get_json(silent=True) or {}).get('reason') or '').strip()
        if not reason:
            abort(400, 'Validation failed', errors={'reason': 'A reason is required'})
        c = db.session.get(Contribution, contribution_id) or abort(404, 'Contribution not found')
        if c.status != 'pending':
            abort(409, f'Only pending contributions can be rejected (this one is {c.status})')
        c.status, c.rejection_reason = 'rejected', reason[:255]
        log_action('contribution_rejected', 'contribution', c.id,
                   {'reason': reason[:255]}, user_id=g.current_user.id)
        db.session.commit()
        return contribution_dict(c), 200


@ns.route('/missing')
class MissingForPeriod(Resource):
    """Active members with no pending/verified contribution for ?year=&month=."""
    @permission_required('contributions:read')
    def get(self):
        try:
            start, end = month_bounds(int(request.args.get('year', 0)),
                                      int(request.args.get('month', 0)))
        except ValueError as e:
            abort(400, str(e))
        recorded = db.session.query(Contribution.account_id).filter(
            Contribution.period_start == start, Contribution.status != 'rejected')
        from ..models import PensionAccount
        q = (Member.query.join(PensionAccount).filter(
            Member.status == 'active', PensionAccount.status == 'active',
            ~PensionAccount.id.in_(recorded)).order_by(Member.last_name))
        return paginate(q, lambda m: {'member_id': m.id, 'membership_number': m.membership_number,
                                      'full_name': m.full_name, 'employer': m.employer.name if m.employer else None}), 200
