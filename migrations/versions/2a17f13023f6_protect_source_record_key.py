
"""protect source record key

Revision ID: 2a17f13023f6
Revises: a94c3c11b886
"""

from typing import Sequence, Union

from alembic import op


revision: str = "2a17f13023f6"
down_revision: Union[str, Sequence[str], None] = "a94c3c11b886"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Prevent changing or clearing an assigned source record key."""

    op.execute("""
        CREATE OR REPLACE FUNCTION prevent_source_record_key_change()
        RETURNS TRIGGER AS $$
        BEGIN
            IF OLD.source_record_key IS NOT NULL
               AND NEW.source_record_key IS DISTINCT FROM OLD.source_record_key
            THEN
                RAISE EXCEPTION
                    'source_record_key is immutable once assigned';
            END IF;

            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.execute("""
        CREATE TRIGGER trg_protect_source_record_key
        BEFORE UPDATE OF source_record_key
        ON expenses
        FOR EACH ROW
        EXECUTE FUNCTION prevent_source_record_key_change();
    """)


def downgrade() -> None:
    """Remove the source record key protection."""

    op.execute("""
        DROP TRIGGER IF EXISTS trg_protect_source_record_key
        ON expenses;
    """)

    op.execute("""
        DROP FUNCTION IF EXISTS prevent_source_record_key_change();
    """)
