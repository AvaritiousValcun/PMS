"""Benefit claims, beneficiaries and interest ledger entries

Revision ID: b7d2e41c9a55
Revises: a1f3c9d27b10
Create Date: 2026-12-01 18:00:00
"""
from alembic import op
import sqlalchemy as sa

revision = 'b7d2e41c9a55'
down_revision = 'a1f3c9d27b10'
branch_labels = None
depends_on = None


def upgrade():
    # SQLite stores enums as plain text, so only server databases need the new values.
    if op.get_bind().dialect.name != 'sqlite':
        op.alter_column('transactions', 'type', existing_nullable=False, type_=sa.Enum(
            'contribution', 'adjustment', 'withdrawal', 'interest', name='transaction_type'))
        op.alter_column('transactions', 'source', existing_nullable=False, type_=sa.Enum(
            'employee', 'employer', 'adjustment', 'interest', 'benefit', name='transaction_source'))

    op.create_table(
        'beneficiaries',
        sa.Column('id', sa.BigInteger().with_variant(sa.Integer(), 'sqlite'), primary_key=True),
        sa.Column('member_id', sa.BigInteger(), sa.ForeignKey('members.id'), nullable=False),
        sa.Column('full_name', sa.String(150), nullable=False),
        sa.Column('relationship', sa.String(50), nullable=False),
        sa.Column('dob', sa.Date()),
        sa.Column('phone', sa.String(30)),
        sa.Column('share_percent', sa.Numeric(5, 2), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('created_by', sa.BigInteger(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
    )
    op.create_index('ix_beneficiaries_member_active', 'beneficiaries', ['member_id', 'is_active'])

    op.create_table(
        'benefit_claims',
        sa.Column('id', sa.BigInteger().with_variant(sa.Integer(), 'sqlite'), primary_key=True),
        sa.Column('reference', sa.String(30), nullable=False, unique=True),
        sa.Column('account_id', sa.BigInteger(), sa.ForeignKey('pension_accounts.id'), nullable=False),
        sa.Column('claim_type', sa.Enum('retirement', 'death', name='claim_type'), nullable=False),
        sa.Column('status', sa.Enum('pending', 'approved', 'rejected', name='claim_status'), nullable=False),
        sa.Column('gross_amount', sa.Numeric(15, 2)),
        sa.Column('requested_by', sa.BigInteger(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('requested_at', sa.DateTime(), nullable=False),
        sa.Column('decided_by', sa.BigInteger(), sa.ForeignKey('users.id')),
        sa.Column('decided_at', sa.DateTime()),
        sa.Column('rejection_reason', sa.String(255)),
    )
    op.create_index('ix_benefit_claims_account_id', 'benefit_claims', ['account_id'])
    op.create_index('ix_benefit_claims_status', 'benefit_claims', ['status'])

    op.create_table(
        'benefit_payouts',
        sa.Column('id', sa.BigInteger().with_variant(sa.Integer(), 'sqlite'), primary_key=True),
        sa.Column('claim_id', sa.BigInteger(), sa.ForeignKey('benefit_claims.id'), nullable=False),
        sa.Column('beneficiary_id', sa.BigInteger(), sa.ForeignKey('beneficiaries.id')),
        sa.Column('payee_name', sa.String(150), nullable=False),
        sa.Column('share_percent', sa.Numeric(5, 2), nullable=False),
        sa.Column('amount', sa.Numeric(15, 2), nullable=False),
    )
    op.create_index('ix_benefit_payouts_claim_id', 'benefit_payouts', ['claim_id'])


def downgrade():
    op.drop_table('benefit_payouts')
    op.drop_table('benefit_claims')
    op.drop_table('beneficiaries')
    if op.get_bind().dialect.name != 'sqlite':
        op.alter_column('transactions', 'type', existing_nullable=False, type_=sa.Enum(
            'contribution', 'adjustment', 'withdrawal', name='transaction_type'))
        op.alter_column('transactions', 'source', existing_nullable=False, type_=sa.Enum(
            'employee', 'employer', 'adjustment', name='transaction_source'))
