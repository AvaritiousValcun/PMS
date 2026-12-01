from datetime import datetime
from .. import db
from .types import BigInt, SmallInt


class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    __table_args__ = (
        db.Index('ix_audit_entity', 'entity_type', 'entity_id'),
        db.Index('ix_audit_timestamp', 'timestamp'),
    )

    id = db.Column(BigInt, primary_key=True)
    # nullable so failed logins for unknown emails can still be recorded
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(100), nullable=False)
    entity_type = db.Column(db.String(50), nullable=False)
    entity_id = db.Column(db.BigInteger)
    details = db.Column(db.JSON)
    ip_address = db.Column(db.String(45))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    user = db.relationship('User', backref=db.backref('audit_logs', lazy='dynamic'))
