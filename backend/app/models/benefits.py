from datetime import datetime
from .. import db
from .types import BigInt


class Beneficiary(db.Model):
    """A person nominated to receive a member's death benefit. Rows are never
    deleted: removing a nominee sets is_active=False so history is kept."""
    __tablename__ = 'beneficiaries'
    __table_args__ = (db.Index('ix_beneficiaries_member_active', 'member_id', 'is_active'),)

    id = db.Column(BigInt, primary_key=True)
    member_id = db.Column(db.BigInteger, db.ForeignKey('members.id'), nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    relationship = db.Column(db.String(50), nullable=False)
    dob = db.Column(db.Date)
    phone = db.Column(db.String(30))
    share_percent = db.Column(db.Numeric(5, 2), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_by = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow,
                           onupdate=datetime.utcnow)

    member = db.relationship('Member', backref=db.backref('beneficiaries', lazy='dynamic'))


class BenefitClaim(db.Model):
    """A request to pay out a member's balance. Maker-checker: the person who
    requests a claim can never be the person who approves it. Approval is the
    ONLY path that writes a benefit debit to the ledger."""
    __tablename__ = 'benefit_claims'

    id = db.Column(BigInt, primary_key=True)
    reference = db.Column(db.String(30), unique=True, nullable=False)
    account_id = db.Column(db.BigInteger, db.ForeignKey('pension_accounts.id'),
                           nullable=False, index=True)
    claim_type = db.Column(db.Enum('retirement', 'death', name='claim_type'), nullable=False)
    status = db.Column(db.Enum('pending', 'approved', 'rejected', name='claim_status'),
                       nullable=False, default='pending', index=True)
    gross_amount = db.Column(db.Numeric(15, 2))      # set at approval, from the ledger
    requested_by = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)
    requested_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    decided_by = db.Column(db.BigInteger, db.ForeignKey('users.id'))
    decided_at = db.Column(db.DateTime)
    rejection_reason = db.Column(db.String(255))

    account = db.relationship('PensionAccount', backref=db.backref('benefit_claims', lazy='dynamic'))
    payouts = db.relationship('BenefitPayout', back_populates='claim',
                              order_by='BenefitPayout.id')


class BenefitPayout(db.Model):
    """Who receives what from an approved claim. Amounts always sum to the
    claim's gross_amount."""
    __tablename__ = 'benefit_payouts'

    id = db.Column(BigInt, primary_key=True)
    claim_id = db.Column(db.BigInteger, db.ForeignKey('benefit_claims.id'),
                         nullable=False, index=True)
    beneficiary_id = db.Column(db.BigInteger, db.ForeignKey('beneficiaries.id'))
    payee_name = db.Column(db.String(150), nullable=False)
    share_percent = db.Column(db.Numeric(5, 2), nullable=False)
    amount = db.Column(db.Numeric(15, 2), nullable=False)

    claim = db.relationship('BenefitClaim', back_populates='payouts')
