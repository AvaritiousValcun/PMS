import uuid
from datetime import date
from flask import request, g
from flask_restx import Namespace, Resource, abort
from sqlalchemy import or_, func
from .. import db
from ..models import Member, PensionAccount, Employer, Transaction, Contribution
from ..auth.decorators import auth_required, permission_required
from ..services.audit import log_action
from ..services.identifiers import membership_number, account_number
from ..services.member_validation import validate_member, ValidationError
from ..services.accounts import account_summary
from ..services.periods import missing_months
from .common import (paginate, member_dict, member_or_404, parse_date_arg,
                     money, iso, contribution_dict)

ns = Namespace('members', description='Member management')
STATUSES = ('active', 'inactive', 'retired', 'deceased')


def _validation_abort(e):
    abort(400, 'Validation failed', errors=e.errors)


@ns.route('')
class MemberList(Resource):
    @permission_required('members:read')
    def get(self):
        q = Member.query.order_by(Member.last_name, Member.first_name)
        s = (request.args.get('q') or '').strip()
        if s:
            like = f'%{s}%'
            q = q.filter(or_(Member.first_name.ilike(like), Member.last_name.ilike(like),
                             Member.membership_number.ilike(like), Member.national_id.ilike(like)))
        if request.args.get('status') in STATUSES:
            q = q.filter(Member.status == request.args['status'])
        if request.args.get('employer_id', '').isdigit():
            q = q.filter(Member.employer_id == int(request.args['employer_id']))
        return paginate(q, member_dict), 200

    @permission_required('members:write')
    def post(self):
        try:
            d = validate_member(request.get_json(silent=True) or {})
        except ValidationError as e:
            _validation_abort(e)
        if d.get('employer_id') and db.session.get(Employer, d['employer_id']) is None:
            abort(400, 'Validation failed', errors={'employer_id': 'Employer not found'})
        if Member.query.filter_by(national_id=d['national_id']).first():
            abort(409, 'A member with this national ID is already registered')
        if Member.query.filter_by(first_name=d['first_name'], last_name=d['last_name'],
                                  dob=d['dob']).first():
            abort(409, 'A member with the same name and date of birth already exists')

        # temporary unique values, replaced with the real numbers once ids exist
        m = Member(membership_number=f'TMP-{uuid.uuid4().hex[:12]}', status='active', **d)
        db.session.add(m)
        db.session.flush()
        m.membership_number = membership_number(m.id)
        acct = PensionAccount(member_id=m.id, account_number=f'TMP-{uuid.uuid4().hex[:12]}')
        db.session.add(acct)
        db.session.flush()
        acct.account_number = account_number(acct.id)
        log_action('member_registered', 'member', m.id,
                   {'membership_number': m.membership_number}, user_id=g.current_user.id)
        db.session.commit()
        return member_dict(m), 201


@ns.route('/me')
class MyProfile(Resource):
    method_decorators = [auth_required]

    def get(self):
        m = g.current_user.member_profile
        if m is None:
            abort(404, 'No member profile is linked to this login')
        return member_dict(m), 200


@ns.route('/<int:member_id>')
class MemberDetail(Resource):
    method_decorators = [auth_required]

    def get(self, member_id):
        return member_dict(member_or_404(member_id)), 200

    @permission_required('members:write')
    def patch(self, member_id):
        m = db.session.get(Member, member_id) or abort(404, 'Member not found')
        data = request.get_json(silent=True) or {}
        try:
            d = validate_member(data, partial=True)
        except ValidationError as e:
            _validation_abort(e)
        if 'status' in data:
            if data['status'] not in STATUSES:
                abort(400, 'Validation failed', errors={'status': f'One of {", ".join(STATUSES)}'})
            d['status'] = data['status']
        if 'national_id' in d and Member.query.filter(
                Member.national_id == d['national_id'], Member.id != m.id).first():
            abort(409, 'A member with this national ID is already registered')
        if not d:
            abort(400, 'Nothing to update')
        for k, v in d.items():
            setattr(m, k, v)
        log_action('member_updated', 'member', m.id,
                   {k: str(v) for k, v in d.items() if k != 'national_id'},
                   user_id=g.current_user.id)
        db.session.commit()
        return member_dict(m), 200


@ns.route('/<int:member_id>/account')
class MemberAccount(Resource):
    method_decorators = [auth_required]

    def get(self, member_id):
        m = member_or_404(member_id)
        a = m.account
        if a is None:
            abort(404, 'Member has no pension account')
        totals = account_summary(a.id)
        return {'account_number': a.account_number, 'status': a.status, 'opened_on': iso(a.opened_on),
                'balance': totals['total'], 'employee_total': totals['employee'],
                'employer_total': totals['employer'], 'adjustment_total': totals['adjustment'],
                'interest_total': totals['interest'], 'benefit_total': totals['benefit'],
                'basis': 'Derived from verified ledger transactions'}, 200


@ns.route('/<int:member_id>/transactions')
class MemberTransactions(Resource):
    method_decorators = [auth_required]

    def get(self, member_id):
        m = member_or_404(member_id)
        q = Transaction.query.filter_by(account_id=m.account.id)
        df, dt = parse_date_arg('from'), parse_date_arg('to')
        if df:
            q = q.filter(func.date(Transaction.posted_at) >= df)
        if dt:
            q = q.filter(func.date(Transaction.posted_at) <= dt)
        q = q.order_by(Transaction.posted_at.desc(), Transaction.id.desc())
        return paginate(q, lambda t: {
            'id': t.id, 'reference': t.reference, 'type': t.type, 'source': t.source,
            'amount': money(t.amount), 'description': t.description,
            'posted_at': iso(t.posted_at)}), 200


@ns.route('/<int:member_id>/contributions')
class MemberContributions(Resource):
    method_decorators = [auth_required]

    def get(self, member_id):
        m = member_or_404(member_id)
        q = Contribution.query.filter_by(account_id=m.account.id)
        if request.args.get('status') in ('pending', 'verified', 'rejected'):
            q = q.filter(Contribution.status == request.args['status'])
        if request.args.get('year', '').isdigit():
            q = q.filter(func.extract('year', Contribution.period_start) == int(request.args['year']))
        return paginate(q.order_by(Contribution.period_start.desc()), contribution_dict), 200


@ns.route('/<int:member_id>/missing-contributions')
class MemberMissing(Resource):
    """Months in [from, to] (YYYY-MM) with no pending/verified contribution."""
    method_decorators = [auth_required]

    def get(self, member_id):
        m = member_or_404(member_id)

        def ym(name, default):
            v = request.args.get(name)
            if not v:
                return default
            try:
                y, mo = v.split('-')
                return int(y), int(mo)
            except ValueError:
                abort(400, f'{name} must be YYYY-MM')

        today = date.today()
        start = ym('from', (m.employment_start_date or m.registered_on).replace(day=1))
        start = start if isinstance(start, tuple) else (start.year, start.month)
        end = ym('to', (today.year, today.month))
        rows = Contribution.query.filter(Contribution.account_id == m.account.id,
                                         Contribution.status != 'rejected').all()
        recorded = {(c.period_start.year, c.period_start.month) for c in rows}
        try:
            missing = missing_months(recorded, start, end)
        except ValueError as e:
            abort(400, str(e))
        return {'member_id': m.id, 'from': f'{start[0]}-{start[1]:02d}',
                'to': f'{end[0]}-{end[1]:02d}',
                'missing': [f'{y}-{mo:02d}' for y, mo in missing]}, 200
