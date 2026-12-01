from datetime import datetime
from . import db
from .types import BigInt

class Report(db.Model):
    __tablename__ = 'reports'
    id = db.Column(BigInt, primary_key=True)
    type = db.Column(db.Enum('member', 'contribution', 'employer_contribution', 'monthly_summary',
                     'statement', 'projection', 'audit', name='report_type'), nullable=False)
    generated_by = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)
    parameters_json = db.Column(db.JSON)
    file_path = db.Column(db.String(255))

    generator = db.relationship('User', backref=db.backref('reports', lazy='dynamic'))
