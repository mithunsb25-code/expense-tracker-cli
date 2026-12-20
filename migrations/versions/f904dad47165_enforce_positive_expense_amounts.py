"""enforce positive expense amounts

Revision ID: f904dad47165
Revises: f855499ef8c8
Create Date: 2026-12-19 23:16:33.299317

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f904dad47165'
down_revision: Union[str, Sequence[str], None] = 'f855499ef8c8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Upgrade schema."""
    op.create_check_constraint(
    "ck_expense_amount_positive",
    "expenses",
    "amount > 0"
)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(
    "ck_expense_amount_positive",
    "expenses",
    type_="check"
)