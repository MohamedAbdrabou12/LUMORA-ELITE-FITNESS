"""Contact form messages.

Revision ID: 0003_contact_messages
Revises: 0002_seed_roles_and_packages
Create Date: 2026-12-02

Additive only: creates one new table and its indexes. No existing table or row is changed.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003_contact_messages"
down_revision: str | None = "0002_seed_roles_and_packages"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "contact_messages",
        sa.Column("lead_id", sa.Uuid(), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=16), server_default="new", nullable=False),
        sa.Column("ip_hash", sa.LargeBinary(length=32), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "char_length(message) BETWEEN 10 AND 2000",
            name=op.f("ck_contact_messages_message_len"),
        ),
        sa.CheckConstraint(
            "status IN ('new', 'handled')", name=op.f("ck_contact_messages_status_valid")
        ),
        sa.ForeignKeyConstraint(
            ["lead_id"],
            ["leads.id"],
            name=op.f("fk_contact_messages_lead_id_leads"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_contact_messages")),
    )
    op.create_index(
        op.f("ix_contact_messages_lead_id"), "contact_messages", ["lead_id"], unique=False
    )
    op.create_index(
        "ix_contact_messages_status_created",
        "contact_messages",
        ["status", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_contact_messages_ip_hash_created",
        "contact_messages",
        ["ip_hash", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_contact_messages_ip_hash_created", table_name="contact_messages")
    op.drop_index("ix_contact_messages_status_created", table_name="contact_messages")
    op.drop_index(op.f("ix_contact_messages_lead_id"), table_name="contact_messages")
    op.drop_table("contact_messages")
