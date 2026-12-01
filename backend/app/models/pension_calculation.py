from datetime import datetime
from .. import db
from .types import BigInt, SmallInt


class PensionCalculation(db.Model):
    """A saved simulation. Inputs are stored so the result can be reproduced
    and explained. Never an official balance."""
    __tablename__ = 'pension_calculations'

    id = db.Column(BigInt, primary_key=True)
    account_id = db.Column(
        db.BigInteger, db.ForeignKey('pension_accounts.id'), nullable=False, index=True)
    created_by = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)
    as_of_date = db.Column(db.Date, nullable=False)

    current_balance = db.Column(db.Numeric(15, 2), nullable=False)
    monthly_employee = db.Column(db.Numeric(15, 2), nullable=False)
    monthly_employer = db.Column(db.Numeric(15, 2), nullable=False)
    years_to_retirement = db.Column(db.Integer, nullable=False)
    assumed_annual_return = db.Column(db.Numeric(6, 4), nullable=False)
    payout_years = db.Column(db.Integer, nullable=False)

    projected_balance = db.Column(db.Numeric(15, 2), nullable=False)
    estimated_monthly_benefit = db.Column(db.Numeric(15, 2), nullable=False)
    methodology = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    account = db.relationship('PensionAccount', back_populates='calculations')
