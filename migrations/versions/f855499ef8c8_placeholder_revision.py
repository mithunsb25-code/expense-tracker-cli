"""second placeholder migration

Revision ID: f855499ef8c8
Revises: 1250ada61cb7
"""

from typing import Sequence, Union

from alembic import op


revision: str = "f855499ef8c8"
down_revision: Union[str, Sequence[str], None] = "1250ada61cb7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """No schema changes in this revision."""
    pass


def downgrade() -> None:
    """No schema changes to reverse."""
    pass