
import json
from datetime import date
from uuid import uuid4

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
                Expense.source_record_key.in_(["990001", "990002"])
            )
        ).all()

    assert len(saved_records) == 0


def test_import_skips_identical_duplicate_source_keys(tmp_path):
    source_key = f"test-{uuid4()}"
    test_file = tmp_path / "duplicate_source.json"

    records = [
        {
            "source_record_key": source_key,
            "category": "Duplicate Test",
            "amount": "200.00",
            "expense_date": "2026-12-20",
            "description": "Source record key duplicate test",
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
                    Expense.source_record_key == source_key
                )
            )

            if expense is not None:
                session.delete(expense)
                session.commit()


def test_import_rejects_conflicting_duplicate_source_keys(tmp_path):
    source_key = f"conflict-{uuid4()}"
    test_file = tmp_path / "conflicting_source.json"

    original_record = {
        "source_record_key": source_key,
        "category": "Conflict Test",
        "amount": "200.00",
        "expense_date": "2026-12-20",
        "description": "Original expense",
    }

    conflicting_record = {
        "source_record_key": source_key,
        "category": "Conflict Test",
        "amount": "500.00",
        "expense_date": "2026-12-20",
        "description": "Changed expense",
    }

    try:
        test_file.write_text(
            json.dumps([original_record]),
            encoding="utf-8"
        )

        first_result = import_expenses_from_json(test_file)
        assert first_result["imported_count"] == 1

        test_file.write_text(
            json.dumps([conflicting_record]),
            encoding="utf-8"
        )

        with pytest.raises(ValueError, match="Import conflict"):
            import_expenses_from_json(test_file)

    finally:
        with SessionLocal() as session:
            expense = session.scalar(
                select(Expense).where(
                    Expense.source_record_key == source_key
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
            "source_record_key": f"uuid-test-{uuid4()}",
            "export_id": str(export_id),
            "category": "UUID Test",
            "amount": "300.00",
            "expense_date": "2026-12-20",
            "description": "Export UUID duplicate test",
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

def test_import_uses_today_when_expense_date_is_missing(tmp_path):
    source_key = f"missing-date-{uuid4()}"
    test_file = tmp_path / "missing_date.json"

    records = [
        {
            "source_record_key": source_key,
            "category": "Missing Date Test",
            "amount": "150.00",
            "description": "Expense without a supplied date",
        }
    ]

    test_file.write_text(
        json.dumps(records),
        encoding="utf-8"
    )

    try:
        result = import_expenses_from_json(test_file)

        assert result["imported_count"] == 1
        assert result["skipped_count"] == 0

        with SessionLocal() as session:
            expense = session.scalar(
                select(Expense).where(
                    Expense.source_record_key == source_key
                )
            )

            assert expense is not None
            assert expense.expense_date == date.today()

    finally:
        with SessionLocal() as session:
            expense = session.scalar(
                select(Expense).where(
                    Expense.source_record_key == source_key
                )
            )

            if expense is not None:
                session.delete(expense)
                session.commit()
