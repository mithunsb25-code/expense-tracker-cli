
"""add export id to expenses

Revision ID: df9fc269d4ac
Revises: 7af5723124d5
"""

from typing import Sequence, Union
import uuid

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = "df9fc269d4ac"
down_revision: Union[str, Sequence[str], None] = "7af5723124d5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add and populate unique export IDs."""

    # 1. Add the column as nullable initially.
    op.add_column(
        "expenses",
        sa.Column(
            "export_id",
            sa.Uuid(),
            nullable=True
        )
    )

    # 2. Assign a unique UUID to every existing expense.
    connection = op.get_bind()

    expenses = connection.execute(
        sa.text("SELECT expense_id FROM expenses")
    ).fetchall()

    for expense in expenses:
        connection.execute(
            sa.text(
                """
                UPDATE expenses
                SET export_id = :export_id
                WHERE expense_id = :expense_id
                """
            ),
            {
               "export_id": uuid.uuid4(),
                "expense_id": expense.expense_id,
            }
        )

    # 3. Make the column mandatory.
    op.alter_column(
        "expenses",
        "export_id",
        existing_type=sa.Uuid(),
        nullable=False
    )

    # 4. Enforce uniqueness.
    op.create_unique_constraint(
        "uq_expenses_export_id",
        "expenses",
        ["export_id"]
    )


def downgrade() -> None:
    """Remove the export ID column."""

    op.drop_constraint(
        "uq_expenses_export_id",
        "expenses",
        type_="unique"
    )

    op.drop_column(
        "expenses",
        "export_id"
    )
