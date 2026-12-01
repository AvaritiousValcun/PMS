from datetime import datetime
from .. import db
from .types import BigInt, SmallInt


class Transaction(db.Model):
    """Append-only ledger. Credits are positive, debits negative. A verified
    contribution produces two rows (employee + employer portion) so the
    employee/employer split is always recoverable from the ledger."""
    __tablename__ = 'transactions'
    __table_args__ = (
        db.UniqueConstraint('contribution_id', 'source',
                            name='uq_transaction_contribution_source'),
        db.Index('ix_transactions_account_posted', 'account_id', 'posted_at'),
    )

    id = db.Column(BigInt, primary_key=True)
    account_id = db.Column(
        db.BigInteger, db.ForeignKey('pension_accounts.id'), nullable=False)
    contribution_id = db.Column(db.BigInteger, db.ForeignKey('contributions.id'))
    type = db.Column(
        db.Enum('contribution', 'adjustment', 'withdrawal', 'interest', name='transaction_type'),
        nullable=False)
    source = db.Column(
        db.Enum('employee', 'employer', 'adjustment', 'interest', 'benefit',
                name='transaction_source'),
        nullable=False)
    amount = db.Column(db.Numeric(15, 2), nullable=False)
    reference = db.Column(db.String(40), unique=True, nullable=False)
    description = db.Column(db.String(255))
    posted_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_by = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)

    account = db.relationship('PensionAccount', back_populates='transactions')
    contribution = db.relationship('Contribution', back_populates='transactions')
