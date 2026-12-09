"""initial tables

Revision ID: 0001_initial
Revises:
"""
import sqlalchemy as sa
from alembic import op

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "project",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("project_key", sa.String(64), nullable=False, unique=True),
        sa.Column("industry", sa.String(128)),
        sa.Column("domain", sa.String(128)),
        sa.Column("tech_stack", sa.JSON),
        sa.Column("period_start", sa.Date),
        sa.Column("period_end", sa.Date),
        sa.Column("status", sa.String(16)),
        sa.Column("client_name", sa.Text),
        sa.Column("full_summary", sa.Text),
        sa.Column("anonymised_summary", sa.Text),
        sa.Column("is_complete", sa.Boolean),
        sa.Column("version", sa.Integer, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
    )
    op.create_table(
        "save_receipt",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("request_id", sa.String(128), nullable=False, unique=True),
        sa.Column("project_key", sa.String(64), nullable=False),
        sa.Column("resulting_version", sa.Integer, nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False),
    )
    op.create_table(
        "directory_person",
        sa.Column("identity", sa.String(256), primary_key=True),
        sa.Column("roles", sa.JSON),
    )
    op.create_table(
        "directory_membership",
        sa.Column("identity", sa.String(256),
                  sa.ForeignKey("directory_person.identity", ondelete="CASCADE"),
                  primary_key=True),
        sa.Column("project_key", sa.String(64), primary_key=True),
    )
    op.create_table(
        "sync_state",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("last_success_at", sa.DateTime),
        sa.Column("last_attempt_at", sa.DateTime),
        sa.Column("last_error", sa.Text),
    )
    op.create_table(
        "usage_event",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("week", sa.String(8), nullable=False),
        sa.Column("role", sa.String(32), nullable=False),
        sa.Column("event_type", sa.String(16), nullable=False),
        sa.Column("tier", sa.String(16), nullable=False),
        sa.Column("filters", sa.JSON),
        sa.Column("project_key", sa.String(64)),
        sa.Column("at", sa.DateTime, nullable=False),
    )
    op.create_table(
        "usage_write_failure",
        sa.Column("week", sa.String(8), primary_key=True),
        sa.Column("count", sa.Integer, nullable=False),
    )
    op.create_table(
        "reference_list",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("as_of", sa.Date, nullable=False),
        sa.Column("loaded_at", sa.DateTime, nullable=False),
        sa.Column("is_current", sa.Boolean, nullable=False),
    )
    op.create_table(
        "reference_list_row",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("list_id", sa.Integer,
                  sa.ForeignKey("reference_list.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_key", sa.String(64), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
    )


def downgrade() -> None:
    raise NotImplementedError("migrations are forward-only")
