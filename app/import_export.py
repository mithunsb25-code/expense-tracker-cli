
import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.database import SessionLocal
from app.models import Category, Expense


def import_expenses_from_json(file_path: str | Path) -> dict:
    """
    Import expenses from JSON into PostgreSQL.

    Features:
    - Preserve original source IDs.
    - Preserve export UUIDs.
    - Convert monetary values to Decimal.
    - Create missing categories.
    - Skip duplicate source IDs and export IDs.
    - Roll back the entire batch if a record is invalid.
    """

    path = Path(file_path)

    try:
        with path.open("r", encoding="utf-8") as file:
            records = json.load(file)

    except FileNotFoundError:
        raise ValueError(f"JSON file not found: {path}")

    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON file: {error}")

    if not isinstance(records, list):
        raise ValueError(
            "The JSON file must contain a list of expenses."
        )

    imported_count = 0
    skipped_count = 0
    imported_total = Decimal("0.00")

    with SessionLocal() as session:
        with session.begin():

            existing_source_ids = set(
                session.scalars(
                    select(Expense.source_id).where(
                        Expense.source_id.is_not(None)
                    )
                ).all()
            )

            existing_export_ids = set(
                session.scalars(
                    select(Expense.export_id)
                ).all()
            )

            seen_source_ids = set(existing_source_ids)
            seen_export_ids = set(existing_export_ids)

            for index, record in enumerate(records, start=1):

                if not isinstance(record, dict):
                    raise ValueError(
                        f"Record {index} must be a JSON object."
                    )

                # Validate source ID
                source_id = record.get("source_id")

                if source_id is not None:
                    if (
                        isinstance(source_id, bool)
                        or not isinstance(source_id, int)
                        or source_id <= 0
                    ):
                        raise ValueError(
                            f"Record {index}: source_id must be a positive integer or null."
                        )

                # Validate export UUID
                export_id_value = record.get("export_id")
                export_id = None

                if export_id_value is not None:
                    try:
                        export_id = UUID(str(export_id_value))
                    except (ValueError, TypeError, AttributeError):
                        raise ValueError(
                            f"Record {index}: export_id must be a valid UUID or null."
                        )

                # Skip previously imported records
                if (
                    source_id is not None
                    and source_id in seen_source_ids
                ):
                    skipped_count += 1
                    continue

                if (
                    export_id is not None
                    and export_id in seen_export_ids
                ):
                    skipped_count += 1
                    continue

                # Validate category
                category_name = record.get("category")

                if (
                    not isinstance(category_name, str)
                    or not category_name.strip()
                ):
                    raise ValueError(
                        f"Record {index}: category is required."
                    )

                category_name = category_name.strip()

                # Validate amount
                amount_value = record.get("amount")

                try:
                    amount = Decimal(str(amount_value))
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
                        f"Record {index}: amount cannot have more than two decimal places."
                    )

                if amount > Decimal("9999999999.99"):
                    raise ValueError(
                        f"Record {index}: amount exceeds the NUMERIC(12,2) limit."
                    )

                # Validate expense date
                date_value = record.get("expense_date")

                if (
                    not isinstance(date_value, str)
                    or not date_value.strip()
                ):
                    raise ValueError(
                        f"Record {index}: expense_date is required."
                    )

                try:
                    expense_date = date.fromisoformat(date_value)
                except ValueError:
                    raise ValueError(
                        f"Record {index}: expense_date must use YYYY-MM-DD format."
                    )

                # Validate description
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

                # Find or create category
                category = session.scalar(
                    select(Category).where(
                        Category.name == category_name
                    )
                )

                if category is None:
                    category = Category(name=category_name)
                    session.add(category)
                    session.flush()

                # Create expense
                expense = Expense(
                    source_id=source_id,
                    export_id=export_id,
                    category_id=category.category_id,
                    amount=amount,
                    expense_date=expense_date,
                    description=description,
                )

                session.add(expense)
                session.flush()

                if source_id is not None:
                    seen_source_ids.add(source_id)

                if expense.export_id is not None:
                    seen_export_ids.add(expense.export_id)

                imported_count += 1
                imported_total += amount

    return {
        "imported_count": imported_count,
        "skipped_count": skipped_count,
        "imported_total": imported_total,
    }


def export_expenses_to_json(file_path: str | Path) -> int:
    """
    Export PostgreSQL expenses to JSON.

    Both original source IDs and permanent export UUIDs
    are preserved.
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
                "source_id": expense.source_id,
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
