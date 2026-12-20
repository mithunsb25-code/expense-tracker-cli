
from datetime import date
from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal
from app.models import Category, Expense


def add_category(name: str) -> Category:
    """Create a new expense category."""

    name = name.strip()

    if not name:
        raise ValueError("Category name cannot be empty.")

    with SessionLocal() as session:
        category = Category(name=name)

        try:
            session.add(category)
            session.commit()
            session.refresh(category)

            return category

        except IntegrityError:
            session.rollback()
            raise ValueError(
                f"Category '{name}' already exists."
            )


def add_expense(
    category_id: int,
    amount: Decimal,
    expense_date: date,
    description: str
) -> Expense:
    """Create a new expense."""

    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, ValueError):
        raise ValueError("Amount must be a valid number.")

    if not amount.is_finite() or amount <= 0:
        raise ValueError(
            "Expense amount must be greater than zero."
        )

    if amount.as_tuple().exponent < -2:
        raise ValueError(
            "Amount cannot have more than two decimal places."
        )

    if not isinstance(expense_date, date):
        raise ValueError("Expense date must be a valid date.")

    description = description.strip()

    if not description:
        raise ValueError("Description cannot be empty.")

    with SessionLocal() as session:
        category = session.get(Category, category_id)

        if category is None:
            raise ValueError("Category does not exist.")

        expense = Expense(
            category_id=category_id,
            amount=amount,
            expense_date=expense_date,
            description=description
        )

        try:
            session.add(expense)
            session.commit()
            session.refresh(expense)

            return expense

        except IntegrityError:
            session.rollback()
            raise ValueError("Could not save the expense.")
def list_expenses() -> list[Expense]:
    """Retrieve all expenses."""

    with SessionLocal() as session:
        statement = (
            select(Expense)
            .order_by(Expense.expense_id)
        )

        expenses = session.scalars(statement).all()

        return expenses
def search_expenses(keyword: str) -> list[Expense]:
    """Search expenses by description."""

    keyword = keyword.strip()

    if not keyword:
        raise ValueError("Search keyword cannot be empty.")

    with SessionLocal() as session:
        statement = (
            select(Expense)
            .where(Expense.description.ilike(f"%{keyword}%"))
            .order_by(Expense.expense_id)
        )

        expenses = session.scalars(statement).all()

        return expenses

def get_total_expenses() -> Decimal:
    """Calculate the total amount of all expenses."""

    with SessionLocal() as session:
        statement = select(Expense.amount)

        amounts = session.scalars(statement).all()

        return sum(amounts, Decimal("0.00"))
from sqlalchemy import func

def get_category_summary() -> list:
    """Calculate total expenses grouped by category."""

    with SessionLocal() as session:
        statement = (
            select(
                Category.name,
                func.sum(Expense.amount).label("total")
            )
            .join(Expense, Category.category_id == Expense.category_id)
            .group_by(Category.name)
            .order_by(Category.name)
        )

        return session.execute(statement).all()
def edit_expense(
    expense_id: int,
    amount: Decimal | None = None,
    expense_date: date | None = None,
    description: str | None = None,
    category_id: int | None = None
) -> Expense:
    """Update an existing expense."""

    with SessionLocal() as session:
        expense = session.get(Expense, expense_id)

        if expense is None:
            raise ValueError("Expense does not exist.")

        if amount is not None:
            try:
                amount = Decimal(str(amount))
            except (InvalidOperation, ValueError):
                raise ValueError("Amount must be a valid number.")

            if not amount.is_finite() or amount <= 0:
                raise ValueError(
                    "Expense amount must be greater than zero."
                )

            if amount.as_tuple().exponent < -2:
                raise ValueError(
                    "Amount cannot have more than two decimal places."
                )

            expense.amount = amount

        if expense_date is not None:
            if not isinstance(expense_date, date):
                raise ValueError("Expense date must be valid.")
            expense.expense_date = expense_date

        if description is not None:
            description = description.strip()

            if not description:
                raise ValueError("Description cannot be empty.")

            expense.description = description

        if category_id is not None:
            category = session.get(Category, category_id)

            if category is None:
                raise ValueError("Category does not exist.")

            expense.category_id = category_id

        session.commit()
        session.refresh(expense)

        return expense
def delete_expense(expense_id: int) -> bool:
    """Delete an expense by its ID."""

    with SessionLocal() as session:
        expense = session.get(Expense, expense_id)

        if expense is None:
            raise ValueError("Expense does not exist.")

        session.delete(expense)
        session.commit()

        return True