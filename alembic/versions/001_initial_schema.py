"""initial schema

Revision ID: 001
Revises: 
Create Date: 2026-03-16 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = '001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        'api_tokens',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('token', sa.String(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('tier', sa.String(), nullable=False),
        sa.Column('rate_limit', sa.Integer(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, default=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('last_used_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('token')
    )
    op.create_index('ix_api_tokens_token', 'api_tokens', ['token'])

    op.create_table(
        'audit_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('audit_id', sa.String(), nullable=False),
        sa.Column('token_id', sa.Integer(), nullable=False),
        sa.Column('provider', sa.String(), nullable=False),
        sa.Column('model', sa.String(), nullable=False),
        sa.Column('prompt', sa.Text(), nullable=True),
        sa.Column('prompt_hash', sa.String(), nullable=True),
        sa.Column('input_params', sa.JSON(), nullable=True),
        sa.Column('output_url', sa.String(), nullable=True),
        sa.Column('watermark_config', sa.JSON(), nullable=True),
        sa.Column('c2pa_manifest', sa.JSON(), nullable=True),
        sa.Column('status', sa.String(), nullable=False),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('processing_time_ms', sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('audit_id'),
        sa.ForeignKeyConstraint(['token_id'], ['api_tokens.id'])
    )
    op.create_index('ix_audit_logs_audit_id', 'audit_logs', ['audit_id'])
    op.create_index('ix_audit_logs_token_id', 'audit_logs', ['token_id'])
    op.create_index('ix_audit_logs_created_at', 'audit_logs', ['created_at'])

def downgrade() -> None:
    op.drop_index('ix_audit_logs_created_at', 'audit_logs')
    op.drop_index('ix_audit_logs_token_id', 'audit_logs')
    op.drop_index('ix_audit_logs_audit_id', 'audit_logs')
    op.drop_table('audit_logs')
    op.drop_index('ix_api_tokens_token', 'api_tokens')
    op.drop_table('api_tokens')
