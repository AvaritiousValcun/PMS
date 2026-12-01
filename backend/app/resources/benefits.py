from datetime import datetime
from flask import request, g
from flask_restx import Namespace, Resource, abort
from .. import db
from ..models import Beneficiary, BenefitClaim, Member
from ..auth.decorators import auth_required, permission_required
from ..auth.permissions import has_permission
from ..services.audit import log_action
from ..services.benefit_rules import BenefitError, parse_share, check_share_total
from ..services.benefits import request_claim, decide_claim, active_beneficiaries
from .common import paginate, member_or_404, iso, money

ns = Namespace('benefits', description='Benefit claims and beneficiaries')


def _fail(e: BenefitError):
    abort(e.status, str(e))


def beneficiary_dict(b):
    return {'id': b.id, 'member_id': b.member_id, 'full_name': b.full_name,
            'relationship': b.relationship, 'dob': iso(b.dob), 'phone': b.phone,
            'share_percent': money(b.share_percent), 'is_active': b.is_active}


def claim_dict(c):
    m = c.account.member
    return {'id': c.id, 'reference': c.reference, 'claim_type': c.claim_type, 'status': c.status,
            'member_id': m.id, 'member_name': m.full_name, 'membership_number': m.membership_number,
            'gross_amount': money(c.gross_amount), 'requested_by': c.requested_by,
            'requested_at': iso(c.requested_at), 'decided_by': c.decided_by,
            'decided_at': iso(c.decided_at), 'rejection_reason': c.rejection_reason,
            'payouts': [{'payee_name': p.payee_name, 'share_percent': money(p.share_percent),
                         'amount': money(p.amount)} for p in c.payouts]}


def _writable_member(member_id):
    """A member may edit their own nominees; officers may edit anyone's."""
    m = member_or_404(member_id)
    own = g.current_user.member_profile
    if not (has_permission(g.roles, 'beneficiaries:write')
            or (has_permission(g.roles, 'self:beneficiaries') and own and own.id == m.id)):
        abort(403, 'You do not have permission to change beneficiaries')
    if m.status != 'active':
        abort(409, 'Beneficiaries can only be changed for active members')
    return m


def _clean(data, partial=False):
    out = {}
    for key, label in (('full_name', 'Name'), ('relationship', 'Relationship')):
        if key in data or not partial:
            v = str(data.get(key) or '').strip()
            if not v:
                abort(400, 'Validation failed', errors={key: f'{label} is required'})
            out[key] = v[:150 if key == 'full_name' else 50]
    if 'phone' in data:
        out['phone'] = (str(data['phone']).strip()[:30] or None) if data['phone'] else None
    if data.get('dob'):
        try:
            out['dob'] = datetime.strptime(data['dob'], '%Y-%m-%d').date()
        except (ValueError, TypeError):
            abort(400, 'Validation failed', errors={'dob': 'Date of birth must be YYYY-MM-DD'})
    return out


@ns.route('/members/<int:member_id>/beneficiaries')
class MemberBeneficiaries(Resource):
    method_decorators = [auth_required]

    def get(self, member_id):
        m = member_or_404(member_id)
        items = active_beneficiaries(m.id)
        total = sum((b.share_percent for b in items), 0)
        return {'items': [beneficiary_dict(b) for b in items],
                'total_percent': str(total), 'complete': total == 100}, 200

    def post(self, member_id):
        m = _writable_member(member_id)
        data = request.get_json(silent=True) or {}
        fields = _clean(data)
        try:
            share = parse_share(data.get('share_percent'))
            check_share_total([b.share_percent for b in active_beneficiaries(m.id)], share)
        except BenefitError as e:
            abort(400, 'Validation failed', errors={'share_percent': str(e)})
        b = Beneficiary(member_id=m.id, share_percent=share, created_by=g.current_user.id, **fields)
        db.session.add(b)
        db.session.flush()
        log_action('beneficiary_added', 'beneficiary', b.id,
                   {'member_id': m.id, 'share': str(share)}, user_id=g.current_user.id)
        db.session.commit()
        return beneficiary_dict(b), 201


@ns.route('/members/<int:member_id>/beneficiaries/<int:beneficiary_id>')
class BeneficiaryDetail(Resource):
    method_decorators = [auth_required]

    def _load(self, member_id, beneficiary_id):
        m = _writable_member(member_id)
        b = Beneficiary.query.filter_by(id=beneficiary_id, member_id=m.id, is_active=True).first()
        return m, b or abort(404, 'Beneficiary not found')

    def patch(self, member_id, beneficiary_id):
        m, b = self._load(member_id, beneficiary_id)
        data = request.get_json(silent=True) or {}
        fields = _clean(data, partial=True)
        if 'share_percent' in data:
            try:
                share = parse_share(data['share_percent'])
                check_share_total([o.share_percent for o in active_beneficiaries(m.id) if o.id != b.id], share)
            except BenefitError as e:
                abort(400, 'Validation failed', errors={'share_percent': str(e)})
            fields['share_percent'] = share
        if not fields:
            abort(400, 'Nothing to update')
        for k, v in fields.items():
            setattr(b, k, v)
        log_action('beneficiary_updated', 'beneficiary', b.id,
                   {k: str(v) for k, v in fields.items() if k != 'phone'}, user_id=g.current_user.id)
        db.session.commit()
        return beneficiary_dict(b), 200

    def delete(self, member_id, beneficiary_id):
        m, b = self._load(member_id, beneficiary_id)
        b.is_active = False
        log_action('beneficiary_removed', 'beneficiary', b.id, {'member_id': m.id},
                   user_id=g.current_user.id)
        db.session.commit()
        return '', 204


@ns.route('/members/<int:member_id>/claims')
class MemberClaims(Resource):
    method_decorators = [auth_required]

    def get(self, member_id):
        m = member_or_404(member_id)
        if m.account is None:
            return {'items': []}, 200
        claims = m.account.benefit_claims.order_by(BenefitClaim.id.desc()).all()
        return {'items': [claim_dict(c) for c in claims]}, 200


@ns.route('/claims')
class ClaimList(Resource):
    @permission_required('benefits:read')
    def get(self):
        q = BenefitClaim.query
        if request.args.get('status') in ('pending', 'approved', 'rejected'):
            q = q.filter(BenefitClaim.status == request.args['status'])
        return paginate(q.order_by(BenefitClaim.id.desc()), claim_dict), 200

    @permission_required('benefits:request')
    def post(self):
        data = request.get_json(silent=True) or {}
        member = db.session.get(Member, data['member_id']) if isinstance(
            data.get('member_id'), int) else None
        if member is None:
            abort(400, 'Validation failed', errors={'member_id': 'Member not found'})
        try:
            claim = request_claim(member, data.get('claim_type'), g.current_user.id)
        except BenefitError as e:
            _fail(e)
        return claim_dict(claim), 201


@ns.route('/claims/<int:claim_id>/approve')
class ClaimApprove(Resource):
    @permission_required('benefits:approve')
    def post(self, claim_id):
        try:
            return claim_dict(decide_claim(claim_id, True, g.current_user.id)), 200
        except BenefitError as e:
            _fail(e)


@ns.route('/claims/<int:claim_id>/reject')
class ClaimReject(Resource):
    @permission_required('benefits:approve')
    def post(self, claim_id):
        reason = (request.get_json(silent=True) or {}).get('reason')
        try:
            return claim_dict(decide_claim(claim_id, False, g.current_user.id, reason)), 200
        except BenefitError as e:
            _fail(e)
