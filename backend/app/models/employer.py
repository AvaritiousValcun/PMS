from datetime import datetime
from .. import db
from .types import BigInt, SmallInt


class Employer(db.Model):
    __tablename__ = 'employers'

    id = db.Column(BigInt, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    registration_number = db.Column(db.String(50), unique=True)
    contact_email = db.Column(db.String(255))
    contact_phone = db.Column(db.String(30))
    address = db.Column(db.Text)
    status = db.Column(
        db.Enum('active', 'inactive', name='employer_status'),
        nullable=False, default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    members = db.relationship('Member', back_populates='employer')
    contributions = db.relationship('Contribution', back_populates='employer')
