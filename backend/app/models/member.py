from datetime import date, datetime
from .. import db
from .types import BigInt, SmallInt


class Member(db.Model):
    """A pension member. A login (user_id) is optional: officers can register
    a member first and the member's portal account can be linked later."""
    __tablename__ = 'members'
    __table_args__ = (
        db.Index('ix_members_last_first', 'last_name', 'first_name'),
    )

    id = db.Column(BigInt, primary_key=True)
    membership_number = db.Column(db.String(20), unique=True, nullable=False)
    user_id = db.Column(
        db.BigInteger, db.ForeignKey('users.id', ondelete='SET NULL'),
        unique=True, nullable=True)
    employer_id = db.Column(
        db.BigInteger, db.ForeignKey('employers.id'), nullable=True, index=True)

    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    dob = db.Column(db.Date, nullable=False)
    national_id = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(255))
    phone = db.Column(db.String(30))

    job_title = db.Column(db.String(120))
    monthly_salary = db.Column(db.Numeric(15, 2))
    employment_start_date = db.Column(db.Date)

    status = db.Column(
        db.Enum('active', 'inactive', 'retired', 'deceased', name='member_status'),
        nullable=False, default='active', index=True)
    registered_on = db.Column(db.Date, nullable=False, default=date.today)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = db.relationship('User', backref=db.backref('member_profile', uselist=False))
    employer = db.relationship('Employer', back_populates='members')
    account = db.relationship(
        'PensionAccount', back_populates='member', uselist=False)

    @property
    def full_name(self) -> str:
        return f'{self.first_name} {self.last_name}'
