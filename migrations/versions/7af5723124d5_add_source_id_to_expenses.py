
"""add source id to expenses

Revision ID: 7af5723124d5
Revises: f904dad47165
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = "7af5723124d5"
down_revision: Union[str, Sequence[str], None] = "f904dad47165"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add source_id and its unique constraint."""

    op.add_column(
        "expenses",
        sa.Column("source_id", sa.Integer(), nullable=True)
    )

    op.create_unique_constraint(
        "uq_expenses_source_id",
        "expenses",
        ["source_id"]
    )


def downgrade() -> None:
    """Remove source_id and its unique constraint."""

    op.drop_constraint(
        "uq_expenses_source_id",
        "expenses",
        type_="unique"
    )

    op.drop_column(
        "expenses",
        "source_id"
    )
