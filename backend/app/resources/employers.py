from flask import request, g
from flask_restx import Namespace, Resource, abort
from sqlalchemy.exc import IntegrityError
from .. import db
from ..models import Employer
from ..auth.decorators import permission_required
from ..services.audit import log_action
from .common import paginate

ns = Namespace('employers', description='Employer records')


def ser(e):
    return {'id': e.id, 'name': e.name, 'registration_number': e.registration_number,
            'contact_email': e.contact_email, 'contact_phone': e.contact_phone,
            'address': e.address, 'status': e.status, 'member_count': len(e.members)}


def _apply(e, data, partial=False):
    if not partial and not (data.get('name') or '').strip():
        abort(400, 'Employer name is required')
    for f in ('name', 'registration_number', 'contact_email', 'contact_phone', 'address'):
        if f in data:
            setattr(e, f, (data[f] or '').strip() or None)
    if 'status' in data:
        if data['status'] not in ('active', 'inactive'):
            abort(400, 'Status must be active or inactive')
        e.status = data['status']


@ns.route('')
class EmployerList(Resource):
    @permission_required('employers:read')
    def get(self):
        q = Employer.query.order_by(Employer.name)
        s = request.args.get('q')
        if s:
            q = q.filter(Employer.name.ilike(f'%{s}%'))
        return paginate(q, ser), 200

    @permission_required('employers:write')
    def post(self):
        e = Employer()
        _apply(e, request.get_json(silent=True) or {})
        db.session.add(e)
        try:
            db.session.flush()
            log_action('employer_created', 'employer', e.id, {'name': e.name}, user_id=g.current_user.id)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            abort(409, 'An employer with that registration number already exists')
        return ser(e), 201


@ns.route('/<int:employer_id>')
class EmployerDetail(Resource):
    @permission_required('employers:read')
    def get(self, employer_id):
        e = db.session.get(Employer, employer_id) or abort(404, 'Employer not found')
        return ser(e), 200

    @permission_required('employers:write')
    def patch(self, employer_id):
        e = db.session.get(Employer, employer_id) or abort(404, 'Employer not found')
        data = request.get_json(silent=True) or {}
        _apply(e, data, partial=True)
        try:
            log_action('employer_updated', 'employer', e.id, data, user_id=g.current_user.id)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            abort(409, 'An employer with that registration number already exists')
        return ser(e), 200
