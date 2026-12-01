from flask import request
from flask_restx import Namespace, Resource
from sqlalchemy import func
from .. import db
from ..models import AuditLog, User
from ..auth.decorators import permission_required
from .common import paginate, parse_date_arg, iso

ns = Namespace('audit-logs', description='Audit trail (read-only)')


def ser(row):
    log, email = row
    return {'id': log.id, 'timestamp': iso(log.timestamp), 'user_id': log.user_id, 'user_email': email,
            'action': log.action, 'entity_type': log.entity_type, 'entity_id': log.entity_id,
            'details': log.details, 'ip_address': log.ip_address}


@ns.route('')
class AuditList(Resource):
    @permission_required('audit:view')
    def get(self):
        q = db.session.query(AuditLog, User.email).outerjoin(User, AuditLog.user_id == User.id)
        a = request.args
        if a.get('action'):
            q = q.filter(AuditLog.action == a['action'])
        if a.get('entity_type'):
            q = q.filter(AuditLog.entity_type == a['entity_type'])
        if a.get('user_id', '').isdigit():
            q = q.filter(AuditLog.user_id == int(a['user_id']))
        df, dt = parse_date_arg('from'), parse_date_arg('to')
        if df:
            q = q.filter(func.date(AuditLog.timestamp) >= df)
        if dt:
            q = q.filter(func.date(AuditLog.timestamp) <= dt)
        return paginate(q.order_by(AuditLog.timestamp.desc(), AuditLog.id.desc()), ser), 200


@ns.route('/actions')
class AuditActions(Resource):
    @permission_required('audit:view')
    def get(self):
        return [r[0] for r in db.session.query(AuditLog.action).distinct().order_by(AuditLog.action)], 200
