
import hashlib
import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.orm import joinedload

from app.database import SessionLocal
from app.models import Category, Expense


def import_expenses_from_json(file_path: str | Path) -> dict:
    """
    Import expenses from JSON into PostgreSQL.

    Features:
    - Supports source_record_key and legacy source_id.
    - Generates a checksum-based key when no source ID exists.
    - Preserves export UUIDs.
    - Validates the complete batch before inserting records.
    - Uses today's date when expense_date is missing or empty.
    - Skips identical duplicates.
    - Rejects conflicting duplicates.
    - Rejects changes to an existing source key's export UUID.
    - Uses Decimal for monetary values.
    - Creates missing categories.
    - Rolls back the entire batch if an error occurs.
    """

    path = Path(file_path)

    try:
        file_bytes = path.read_bytes()
        records = json.loads(file_bytes.decode("utf-8"))

    except FileNotFoundError:
        raise ValueError(f"JSON file not found: {path}")

    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError("The file does not contain valid UTF-8 JSON.")

    checksum = hashlib.sha256(file_bytes).hexdigest()

    if not isinstance(records, list):
        raise ValueError(
            "The JSON file must contain a list of expenses."
        )

    # PASS 1: Validate and normalize the complete batch.
    validated_records = []

    for index, record in enumerate(records, start=1):

        if not isinstance(record, dict):
            raise ValueError(
                f"Record {index} must be a JSON object."
            )

        # Support the new field and the legacy source_id field.
        source_key_value = record.get("source_record_key")

        if source_key_value is None:
            source_key_value = record.get("source_id")

        if source_key_value is not None:

            if isinstance(source_key_value, bool):
                raise ValueError(
                    f"Record {index}: source identifier is invalid."
                )

            source_key = str(source_key_value).strip()

            if not source_key or len(source_key) > 100:
                raise ValueError(
                    f"Record {index}: source_record_key "
                    "must contain 1 to 100 characters."
                )

        else:
            # Deterministic fallback for records without source identifiers.
            source_key = f"file:{checksum}:{index}"

        # Validate export UUID.
        export_id_value = record.get("export_id")
        export_id = None

        if export_id_value is not None:
            try:
                export_id = UUID(str(export_id_value))
            except (ValueError, TypeError, AttributeError):
                raise ValueError(
                    f"Record {index}: export_id must be a valid UUID."
                )

        # Validate category.
        category_name = record.get("category")

        if (
            not isinstance(category_name, str)
            or not category_name.strip()
        ):
            raise ValueError(
                f"Record {index}: category is required."
            )

        category_name = category_name.strip()

        # Validate amount.
        try:
            amount = Decimal(str(record.get("amount")))
        except (
            InvalidOperation,
            TypeError,
            ValueError
        ):
            raise ValueError(
                f"Record {index}: amount must be a valid number."
            )

        if not amount.is_finite() or amount <= 0:
            raise ValueError(
                f"Record {index}: amount must be greater than zero."
            )

        if amount.as_tuple().exponent < -2:
            raise ValueError(
                f"Record {index}: amount cannot have more than "
                "two decimal places."
            )

        if amount > Decimal("9999999999.99"):
            raise ValueError(
                f"Record {index}: amount exceeds the NUMERIC(12,2) limit."
            )

        # Validate date.
        # Missing or empty dates use the date of import.
        date_value = record.get("expense_date")

        if date_value is None or (
            isinstance(date_value, str) and not date_value.strip()
        ):
            expense_date = date.today()

        elif not isinstance(date_value, str):
            raise ValueError(
                f"Record {index}: expense_date must be a string."
            )

        else:
            try:
                expense_date = date.fromisoformat(date_value)
            except ValueError:
                raise ValueError(
                    f"Record {index}: expense_date must use "
                    "YYYY-MM-DD format."
                )

        # Validate description.
        description = record.get("description")

        if (
            not isinstance(description, str)
            or not description.strip()
        ):
            raise ValueError(
                f"Record {index}: description is required."
            )

        description = description.strip()

        if len(description) > 255:
            raise ValueError(
                f"Record {index}: description cannot exceed 255 characters."
            )

        validated_records.append({
            "source_record_key": source_key,
            "export_id": export_id,
            "category": category_name,
            "amount": amount,
            "expense_date": expense_date,
            "description": description,
        })

    def same_content(existing, incoming):
        return (
            existing.category.name.casefold()
            == incoming["category"].casefold()
            and existing.amount == incoming["amount"]
            and existing.expense_date == incoming["expense_date"]
            and existing.description == incoming["description"]
        )

    # PASS 2: Check duplicates and insert in one transaction.
    imported_count = 0
    skipped_count = 0
    imported_total = Decimal("0.00")

    with SessionLocal() as session:
        with session.begin():

            existing_expenses = session.scalars(
                select(Expense).options(
                    joinedload(Expense.category)
                )
            ).all()

            existing_by_key = {
                expense.source_record_key: expense
                for expense in existing_expenses
                if expense.source_record_key is not None
            }

            existing_by_export_id = {
                expense.export_id: expense
                for expense in existing_expenses
                if expense.export_id is not None
            }

            seen_keys = {}
            seen_export_ids = {}

            for record in validated_records:

                source_key = record["source_record_key"]
                export_id = record["export_id"]

                existing_key_record = (
                    existing_by_key.get(source_key)
                    or seen_keys.get(source_key)
                )

                existing_uuid_record = None

                if export_id is not None:
                    existing_uuid_record = (
                        existing_by_export_id.get(export_id)
                        or seen_export_ids.get(export_id)
                    )

                duplicate_records = [
                    item for item in (
                        existing_key_record,
                        existing_uuid_record
                    )
                    if item is not None
                ]

                if duplicate_records:

                    # If an incoming UUID is supplied, an existing
                    # source key must retain its original UUID.
                    # If no UUID is supplied, preserve the database UUID.
                    if (
                        existing_key_record is not None
                        and export_id is not None
                        and existing_key_record.export_id != export_id
                    ):
                        raise ValueError(
                            f"Import conflict: source key '{source_key}' "
                            "already exists with a different export UUID."
                        )

                    # Matching identifiers must have identical content.
                    if not all(
                        same_content(item, record)
                        for item in duplicate_records
                    ):
                        raise ValueError(
                            f"Import conflict: source key '{source_key}' "
                            "or export UUID already exists with different content."
                        )

                    skipped_count += 1
                    continue

                # Find category without creating case-only duplicates.
                category = session.scalar(
                    select(Category).where(
                        func.lower(Category.name)
                        == record["category"].casefold()
                    )
                )

                if category is None:
                    category = Category(name=record["category"])
                    session.add(category)
                    session.flush()

                expense = Expense(
                    source_record_key=source_key,
                    export_id=export_id,
                    category_id=category.category_id,
                    amount=record["amount"],
                    expense_date=record["expense_date"],
                    description=record["description"],
                )

                session.add(expense)
                session.flush()

                seen_keys[source_key] = expense

                if expense.export_id is not None:
                    seen_export_ids[expense.export_id] = expense

                imported_count += 1
                imported_total += record["amount"]

    return {
        "imported_count": imported_count,
        "skipped_count": skipped_count,
        "imported_total": imported_total,
    }


def export_expenses_to_json(file_path: str | Path) -> int:
    """
    Export PostgreSQL expenses to JSON.

    Preserves source_record_key and export UUID.
    """

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with SessionLocal() as session:

        expenses = session.scalars(
            select(Expense)
            .options(joinedload(Expense.category))
            .order_by(Expense.expense_id)
        ).all()

        records = []

        for expense in expenses:

            records.append({
                "source_record_key": expense.source_record_key,
                "export_id": str(expense.export_id),
                "category": expense.category.name,
                "amount": str(expense.amount),
                "expense_date": expense.expense_date.isoformat(),
                "description": expense.description,
            })

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            records,
            file,
            indent=4,
            ensure_ascii=False
        )

    return len(records)
