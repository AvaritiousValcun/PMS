from datetime import datetime
from .. import db
from .types import BigInt, SmallInt


class AIConversation(db.Model):
    __tablename__ = 'ai_conversations'

    id = db.Column(BigInt, primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False, index=True)
    session_id = db.Column(db.String(100), nullable=False, unique=True)
    started_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    ended_at = db.Column(db.DateTime)

    user = db.relationship('User', backref=db.backref('ai_conversations', lazy='dynamic'))
    messages = db.relationship(
        'AIMessage', back_populates='conversation', order_by='AIMessage.id',
        cascade='all, delete-orphan')


class AIMessage(db.Model):
    __tablename__ = 'ai_messages'

    id = db.Column(BigInt, primary_key=True)
    conversation_id = db.Column(
        db.BigInteger, db.ForeignKey('ai_conversations.id', ondelete='CASCADE'),
        nullable=False, index=True)
    role = db.Column(db.Enum('user', 'assistant', name='ai_role'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    # which kind of knowledge the answer drew on: education, account, or projection
    answer_type = db.Column(
        db.Enum('general', 'account', 'projection', 'navigation', 'fallback',
                name='ai_answer_type'))
    provider = db.Column(db.String(40))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    conversation = db.relationship('AIConversation', back_populates='messages')
