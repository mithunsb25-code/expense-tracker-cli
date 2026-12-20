from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError

from app.database import SessionLocal
from app.models import Expense
from decimal import Decimal
from app.models import Category, Expense
from app.services import (
    add_expense,
    edit_expense,
    delete_expense,
    get_total_expenses,
    get_category_summary,
    list_expenses,
    search_expenses,
)

def test_list_expenses():
    expenses = list_expenses()

    assert isinstance(expenses, list)


def test_get_total_expenses():
    total = get_total_expenses()

    assert isinstance(total, Decimal)
    assert total >= Decimal("0.00")
import pytest

from datetime import date

def test_add_expense_rejects_zero_amount():
    with pytest.raises(ValueError, match="greater than zero"):
        add_expense(
            category_id=2,
            amount=Decimal("0.00"),
            expense_date=date.today(),
            description="Invalid zero expense"
        )


def test_add_expense_rejects_negative_amount():
    with pytest.raises(ValueError, match="greater than zero"):
        add_expense(
            category_id=2,
            amount=Decimal("-100.00"),
            expense_date=date.today(),
            description="Invalid negative expense"
        )
def test_add_expense_rejects_missing_category():
    with pytest.raises(ValueError, match="Category does not exist"):
        add_expense(
            category_id=99999,
            amount=Decimal("100.00"),
            expense_date=date.today(),
            description="Invalid category test"
        )
def test_database_rejects_invalid_expense_and_rolls_back():
    with SessionLocal() as session:
        invalid_expense = Expense(
            category_id=2,
            amount=Decimal("-50.00"),
            expense_date=date.today(),
            description="Rollback test"
        )

        session.add(invalid_expense)

        with pytest.raises(DBAPIError):
            session.commit()

        session.rollback()

    # Verify that the invalid record was not saved.
    with SessionLocal() as session:
        statement = select(Expense).where(
            Expense.description == "Rollback test"
        )

        saved_expense = session.scalars(statement).first()

        assert saved_expense is None

def test_expense_persists_across_sessions():
    # Session 1: Save an expense
    with SessionLocal() as session:
        category = session.scalars(
            select(Category).where(Category.name == "Food")
        ).first()

        expense = Expense(
            category_id=category.category_id,
            amount=Decimal("125.50"),
            expense_date=date.today(),
            description="Persistence test"
        )

        session.add(expense)
        session.commit()
        saved_expense_id = expense.expense_id

    # Session 2: Retrieve the saved expense
    with SessionLocal() as session:
        saved_expense = session.get(Expense, saved_expense_id)

        assert saved_expense is not None
        assert saved_expense.amount == Decimal("125.50")
        assert saved_expense.description == "Persistence test"
def test_edit_expense():
    # Create an expense to edit
    expense = add_expense(
        category_id=2,
        amount=Decimal("200.00"),
        expense_date=date.today(),
        description="Original expense"
    )

    # Edit the expense
    updated_expense = edit_expense(
        expense_id=expense.expense_id,
        amount=Decimal("350.00"),
        description="Updated expense"
    )

    # Verify the changes
    assert updated_expense.amount == Decimal("350.00")
    assert updated_expense.description == "Updated expense"
def test_delete_expense():
    # Create an expense to delete
    expense = add_expense(
        category_id=2,
        amount=Decimal("150.00"),
        expense_date=date.today(),
        description="Expense to delete"
    )

    expense_id = expense.expense_id

    # Delete the expense
    result = delete_expense(expense_id)

    assert result is True

    # Verify that the expense no longer exists
    with SessionLocal() as session:
        deleted_expense = session.get(Expense, expense_id)

        assert deleted_expense is None
def test_category_summary_matches_direct_sql():
    # Get summary using SQLAlchemy service
    orm_summary = get_category_summary()

    orm_results = {
        row.name: row.total
        for row in orm_summary
    }

    # Get summary using direct SQL
    with SessionLocal() as session:
        sql_results = session.execute(
            text("""
                SELECT c.name, SUM(e.amount) AS total
                FROM categories AS c
                JOIN expenses AS e
                    ON c.category_id = e.category_id
                GROUP BY c.name
                ORDER BY c.name
            """)
        ).all()

    direct_sql_results = {
        row.name: row.total
        for row in sql_results
    }

    # Compare both results
    assert orm_results == direct_sql_results
def test_search_expenses():
    # Create an expense
    add_expense(
        category_id=2,
        amount=Decimal("275.00"),
        expense_date=date.today(),
        description="Office supplies purchase"
    )

    # Search using part of the description
    results = search_expenses("Office supplies")

    assert len(results) >= 1
    assert any(
        expense.description == "Office supplies purchase"
        for expense in results
    )


def test_search_expenses_rejects_empty_keyword():
    with pytest.raises(ValueError, match="Search keyword cannot be empty"):
        search_expenses("   ")
def test_search_treats_sql_injection_like_input_as_data():
    results = search_expenses("' OR 1=1 --")

    assert isinstance(results, list)