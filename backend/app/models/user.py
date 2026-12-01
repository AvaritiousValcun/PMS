from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from .. import db
from .types import BigInt, SmallInt

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(BigInt, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    status = db.Column(db.Enum('active', 'disabled', 'pending', name='user_status'), nullable=False, default='active')
    last_login_at = db.Column(db.DateTime)
    failed_login_count = db.Column(db.Integer, nullable=False, default=0)
    locked_until = db.Column(db.DateTime)
    must_change_password = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    roles = db.relationship('UserRole', back_populates='user', cascade='all, delete-orphan')

    @property
    def role_names(self):
        return sorted(ur.role.name for ur in self.roles)

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(SmallInt, primary_key=True)
    name = db.Column(db.Enum('admin', 'officer', 'member', 'auditor', name='role_name'), unique=True, nullable=False)
    description = db.Column(db.Text)

    users = db.relationship('UserRole', back_populates='role')

class UserRole(db.Model):
    __tablename__ = 'user_roles'
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)
    role_id = db.Column(db.SmallInteger, db.ForeignKey('roles.id', ondelete='RESTRICT'), primary_key=True)

    user = db.relationship('User', back_populates='roles')
    role = db.relationship('Role', back_populates='users')


class RevokedToken(db.Model):
    """JWT ids that were logged out or refreshed. Rows can be purged once expires_at has passed."""
    __tablename__ = 'revoked_tokens'
    jti = db.Column(db.String(64), primary_key=True)
    expires_at = db.Column(db.DateTime, nullable=False, index=True)
    revoked_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
