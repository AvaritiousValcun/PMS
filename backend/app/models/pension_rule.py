from datetime import datetime
from .. import db
from .types import BigInt, SmallInt


class PensionRule(db.Model):
    """Configurable pension rules (rates, retirement age, ...)."""
    __tablename__ = 'pension_rules'

    id = db.Column(SmallInt, primary_key=True)
    key = db.Column(db.String(60), unique=True, nullable=False)
    value = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    updated_by = db.Column(db.BigInteger, db.ForeignKey('users.id'))
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
