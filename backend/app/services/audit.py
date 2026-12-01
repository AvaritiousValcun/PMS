from flask import request, has_request_context
from .. import db
from ..models import AuditLog


def log_action(action, entity_type, entity_id=None, details=None, user_id=None, commit=False):
    """Record a sensitive operation. By default joins the caller's transaction so
    the audit row and the change commit (or roll back) together."""
    ip = request.remote_addr if has_request_context() else None
    db.session.add(AuditLog(user_id=user_id, action=action, entity_type=entity_type,
                            entity_id=entity_id, details=details, ip_address=ip))
    if commit:
        db.session.commit()
