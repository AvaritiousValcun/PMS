from datetime import datetime
from .. import db
from .types import BigInt, SmallInt


class Contribution(db.Model):
    """A monthly contribution record. Only a *verified* contribution posts to
    the ledger (see Transaction). One record per account per period."""
    __tablename__ = 'contributions'
    __table_args__ = (
        db.UniqueConstraint('account_id', 'period_start', 'period_end',
                            name='uq_contribution_account_period'),
        db.CheckConstraint('employee_amount >= 0', name='ck_contrib_employee_nonneg'),
        db.CheckConstraint('employer_amount >= 0', name='ck_contrib_employer_nonneg'),
        db.CheckConstraint('period_end >= period_start', name='ck_contrib_period_order'),
        db.Index('ix_contributions_status_period', 'status', 'period_start'),
    )

    id = db.Column(BigInt, primary_key=True)
    account_id = db.Column(
        db.BigInteger, db.ForeignKey('pension_accounts.id'), nullable=False, index=True)
    employer_id = db.Column(db.BigInteger, db.ForeignKey('employers.id'), index=True)

    contribution_date = db.Column(db.Date, nullable=False)
    period_start = db.Column(db.Date, nullable=False)
    period_end = db.Column(db.Date, nullable=False)
    employee_amount = db.Column(db.Numeric(15, 2), nullable=False, default=0)
    employer_amount = db.Column(db.Numeric(15, 2), nullable=False, default=0)
    reference_code = db.Column(db.String(30), unique=True, nullable=False)

    status = db.Column(
        db.Enum('pending', 'verified', 'rejected', name='contribution_status'),
        nullable=False, default='pending')
    recorded_by = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)
    verified_by = db.Column(db.BigInteger, db.ForeignKey('users.id'))
    verified_at = db.Column(db.DateTime)
    rejection_reason = db.Column(db.String(255))

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    account = db.relationship('PensionAccount', back_populates='contributions')
    employer = db.relationship('Employer', back_populates='contributions')
    transactions = db.relationship('Transaction', back_populates='contribution')

    @property
    def total_amount(self):
        return (self.employee_amount or 0) + (self.employer_amount or 0)
