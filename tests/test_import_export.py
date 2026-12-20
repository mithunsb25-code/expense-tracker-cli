
import json
from uuid import UUID, uuid4

import pytest
from sqlalchemy import select

from app.database import SessionLocal
from app.models import Expense
from app.import_export import import_expenses_from_json


def test_invalid_import_batch_rolls_back(tmp_path):
    test_file = tmp_path / "invalid_batch.json"

    records = [
        {
            "source_id": 990001,
            "category": "Rollback Test",
            "amount": "100.00",
            "expense_date": "2026-12-20",
            "description": "Valid record for rollback test",
        },
        {
            "source_id": 990002,
            "category": "Rollback Test",
            "amount": "-50.00",
            "expense_date": "2026-12-20",
            "description": "Invalid negative amount",
        },
    ]

    test_file.write_text(
        json.dumps(records),
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="greater than zero"):
        import_expenses_from_json(test_file)

    with SessionLocal() as session:
        saved_records = session.scalars(
            select(Expense).where(
                Expense.source_id.in_([990001, 990002])
            )
        ).all()

    assert len(saved_records) == 0


def test_import_skips_duplicate_source_ids(tmp_path):
    source_id = uuid4().int % 2_000_000_000 + 1
    test_file = tmp_path / "duplicate_source.json"

    records = [
        {
            "source_id": source_id,
            "category": "Duplicate Test",
            "amount": "200.00",
            "expense_date": "2026-12-20",
            "description": "Source ID duplicate test",
        }
    ]

    test_file.write_text(
        json.dumps(records),
        encoding="utf-8"
    )

    try:
        first_result = import_expenses_from_json(test_file)
        second_result = import_expenses_from_json(test_file)

        assert first_result["imported_count"] == 1
        assert first_result["skipped_count"] == 0

        assert second_result["imported_count"] == 0
        assert second_result["skipped_count"] == 1

    finally:
        with SessionLocal() as session:
            expense = session.scalar(
                select(Expense).where(
                    Expense.source_id == source_id
                )
            )

            if expense is not None:
                session.delete(expense)
                session.commit()


def test_import_skips_duplicate_export_ids(tmp_path):
    export_id = uuid4()
    test_file = tmp_path / "duplicate_export.json"

    records = [
        {
            "source_id": None,
            "export_id": str(export_id),
            "category": "UUID Test",
            "amount": "300.00",
            "expense_date": "2026-12-20",
            "description": "Export ID duplicate test",
        }
    ]

    test_file.write_text(
        json.dumps(records),
        encoding="utf-8"
    )

    try:
        first_result = import_expenses_from_json(test_file)
        second_result = import_expenses_from_json(test_file)

        assert first_result["imported_count"] == 1
        assert first_result["skipped_count"] == 0

        assert second_result["imported_count"] == 0
        assert second_result["skipped_count"] == 1

    finally:
        with SessionLocal() as session:
            expense = session.scalar(
                select(Expense).where(
                    Expense.export_id == export_id
                )
            )

            if expense is not None:
                session.delete(expense)
                session.commit()
