"""Standardize organization roles to admin and member.

Revision ID: 8f2c1a6d9b40
Revises: ccc0f7723905
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "8f2c1a6d9b40"
down_revision: Union[str, Sequence[str], None] = "ccc0f7723905"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    # Remove legacy enum CHECK constraints before converting values.
    for table in ("users", "invitations"):
        if table not in inspector.get_table_names():
            continue
        for constraint in inspector.get_check_constraints(table):
            sqltext = (constraint.get("sqltext") or "").lower()
            if "role" in sqltext and constraint.get("name"):
                op.drop_constraint(constraint["name"], table, type_="check")

    op.execute(
        sa.text("UPDATE users SET role = 'member' WHERE role IN ('recruiter', 'hiring_manager')")
    )
    op.execute(
        sa.text("UPDATE invitations SET role = 'member' WHERE role IN ('recruiter', 'hiring_manager')")
    )


def downgrade() -> None:
    # Downgrade maps all members to recruiter; historical distinction is lost.
    op.execute(sa.text("UPDATE users SET role = 'recruiter' WHERE role = 'member'"))
    op.execute(sa.text("UPDATE invitations SET role = 'recruiter' WHERE role = 'member'"))
