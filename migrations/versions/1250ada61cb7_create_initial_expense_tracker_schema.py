
"""create initial expense tracker schema

Revision ID: 1250ada61cb7
Revises:
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "1250ada61cb7"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create the initial categories and expenses tables."""

    op.create_table(
        "categories",
        sa.Column(
            "category_id",
            sa.Integer(),
            autoincrement=True,
            nullable=False
        ),
        sa.Column(
            "name",
            sa.String(length=100),
            nullable=False
        ),
        sa.PrimaryKeyConstraint("category_id"),
        sa.UniqueConstraint("name")
    )

    op.create_table(
        "expenses",
        sa.Column(
            "expense_id",
            sa.Integer(),
            autoincrement=True,
            nullable=False
        ),
        sa.Column(
            "category_id",
            sa.Integer(),
            nullable=False
        ),
        sa.Column(
            "amount",
            sa.Numeric(precision=12, scale=2),
            nullable=False
        ),
        sa.Column(
            "expense_date",
            sa.Date(),
            nullable=False
        ),
        sa.Column(
            "description",
            sa.String(length=255),
            nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["category_id"],
            ["categories.category_id"]
        ),
        sa.PrimaryKeyConstraint("expense_id")
    )


def downgrade() -> None:
    """Remove the initial tables."""

    op.drop_table("expenses")
    op.drop_table("categories")
