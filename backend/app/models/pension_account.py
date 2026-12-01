from datetime import date, datetime
from .. import db
from .types import BigInt, SmallInt


class PensionAccount(db.Model):
    """One account per member. No balance column on purpose: the balance is
    always SUM(transactions.amount) so it cannot drift from the ledger."""
    __tablename__ = 'pension_accounts'

    id = db.Column(BigInt, primary_key=True)
    member_id = db.Column(
        db.BigInteger, db.ForeignKey('members.id'), unique=True, nullable=False)
    account_number = db.Column(db.String(20), unique=True, nullable=False)
    status = db.Column(
        db.Enum('active', 'suspended', 'closed', name='account_status'),
        nullable=False, default='active')
    opened_on = db.Column(db.Date, nullable=False, default=date.today)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    member = db.relationship('Member', back_populates='account')
    contributions = db.relationship('Contribution', back_populates='account')
    transactions = db.relationship(
        'Transaction', back_populates='account', order_by='Transaction.posted_at')
    calculations = db.relationship('PensionCalculation', back_populates='account')
