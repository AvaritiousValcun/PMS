from flask import request, g
from flask_restx import Namespace, Resource, abort
from .. import db
from ..models import PensionRule
from ..auth.decorators import auth_required, permission_required
from ..services.audit import log_action
from ..services.rule_validation import validate_rule, RULE_SPECS
from ..services.rules import DEFAULTS
from .common import iso

ns = Namespace('rules', description='Configurable pension rules')


def ser(key, row):
    return {'key': key, 'value': row.value if row else DEFAULTS[key],
            'description': row.description if row else None,
            'updated_at': iso(row.updated_at) if row else None,
            'min': str(RULE_SPECS[key][1]), 'max': str(RULE_SPECS[key][2])}


@ns.route('')
class RuleList(Resource):
    @auth_required
    def get(self):
        rows = {r.key: r for r in PensionRule.query.all()}
        return [ser(k, rows.get(k)) for k in RULE_SPECS], 200


@ns.route('/<string:key>')
class RuleDetail(Resource):
    @permission_required('rules:manage')
    def patch(self, key):
        if key not in RULE_SPECS:
            abort(404, 'Unknown rule')
        try:
            value = validate_rule(key, (request.get_json(silent=True) or {}).get('value'))
        except ValueError as e:
            abort(400, str(e))
        row = PensionRule.query.filter_by(key=key).first()
        old = row.value if row else DEFAULTS[key]
        if row is None:
            row = PensionRule(key=key, value=value)
            db.session.add(row)
        row.value, row.updated_by = value, g.current_user.id
        db.session.flush()
        log_action('rule_changed', 'pension_rule', row.id, {'key': key, 'old': old, 'new': value},
                   user_id=g.current_user.id)
        db.session.commit()
        return ser(key, row), 200
