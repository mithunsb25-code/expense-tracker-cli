
"""rename source id to source record key

Revision ID: a94c3c11b886
Revises: df9fc269d4ac
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a94c3c11b886"
down_revision: Union[str, Sequence[str], None] = "df9fc269d4ac"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Rename source_id and convert it to a string key."""

    op.drop_constraint(
        "uq_expenses_source_id",
        "expenses",
        type_="unique"
    )

    op.alter_column(
        "expenses",
        "source_id",
        new_column_name="source_record_key",
        existing_type=sa.Integer(),
        type_=sa.String(length=100),
        existing_nullable=True,
        postgresql_using="source_id::text"
    )

    op.create_unique_constraint(
        "uq_expenses_source_record_key",
        "expenses",
        ["source_record_key"]
    )


def downgrade() -> None:
    """Restore the original integer source_id column."""

    op.drop_constraint(
        "uq_expenses_source_record_key",
        "expenses",
        type_="unique"
    )

    op.alter_column(
        "expenses",
        "source_record_key",
        new_column_name="source_id",
        existing_type=sa.String(length=100),
        type_=sa.Integer(),
        existing_nullable=True,
        postgresql_using="source_record_key::integer"
    )

    op.create_unique_constraint(
        "uq_expenses_source_id",
        "expenses",
        ["source_id"]
    )
