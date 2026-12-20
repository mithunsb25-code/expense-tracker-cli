
from datetime import date
from decimal import Decimal

from sqlalchemy import event, inspect, select
from sqlalchemy.orm import joinedload

from app.database import engine, SessionLocal
from app.models import Category, Expense


query_count = 0


def count_queries(conn, cursor, statement, parameters, context, executemany):
    global query_count
    query_count += 1


def run_lazy_loading_demo():
    global query_count
    query_count = 0

    event.listen(engine, "before_cursor_execute", count_queries)

    try:
        with SessionLocal() as session:
            expenses = session.scalars(select(Expense)).all()

            for expense in expenses:
                print(expense.description, "-", expense.category.name)

        print("\nLazy loading SQL queries:", query_count)

    finally:
        event.remove(engine, "before_cursor_execute", count_queries)


def run_eager_loading_demo():
    global query_count
    query_count = 0

    event.listen(engine, "before_cursor_execute", count_queries)

    try:
        with SessionLocal() as session:
            expenses = session.scalars(
                select(Expense).options(joinedload(Expense.category))
            ).all()

            for expense in expenses:
                print(expense.description, "-", expense.category.name)

        print("\nEager loading SQL queries:", query_count)

    finally:
        event.remove(engine, "before_cursor_execute", count_queries)


def run_orm_concepts_demo():
    print("\n========== ORM CONCEPTS DEMONSTRATION ==========")

    with SessionLocal() as session:
        try:
            # 1. Identity Map
            expense_id = session.scalars(
                select(Expense.expense_id).limit(1)
            ).first()

            if expense_id is None:
                print("No existing expense is available for this demonstration.")
                return

            first_expense = session.get(Expense, expense_id)
            second_expense = session.get(Expense, expense_id)

            print("\n1. IDENTITY MAP")
            print("Same Python object:", first_expense is second_expense)

            # 2. Transient state
            category_id = session.scalars(
                select(Category.category_id).limit(1)
            ).first()

            if category_id is None:
                print("No category is available for this demonstration.")
                return

            temporary_expense = Expense(
                category_id=category_id,
                amount=Decimal("1.00"),
                expense_date=date.today(),
                description="Temporary ORM demonstration record"
            )

            print("\n2. TRANSIENT STATE")
            print("Transient:", inspect(temporary_expense).transient)

            # 3. Pending state
            session.add(temporary_expense)

            print("\n3. PENDING STATE")
            print("Pending:", inspect(temporary_expense).pending)

            # 4. Flush and persistent state
            session.flush()

            print("\n4. FLUSH AND PERSISTENT STATE")
            print("Generated expense ID:", temporary_expense.expense_id)
            print("Persistent:", inspect(temporary_expense).persistent)
            print("The INSERT was sent to PostgreSQL, but not committed.")

            # 5. Unit of Work
            print("\n5. UNIT OF WORK")
            print("SQLAlchemy tracked the new expense in the session.")
            print("It sent the INSERT when flush() was called.")

            # 6. Detached state
            session.expunge(first_expense)

            print("\n6. DETACHED STATE")
            print("Detached:", inspect(first_expense).detached)

            # 7. Rollback
            session.rollback()

            print("\n7. ROLLBACK")
            print("Transaction rolled back.")
            print("Temporary expense was not permanently saved.")

        finally:
            session.rollback()


if __name__ == "__main__":
    print("\n========== LAZY LOADING ==========")
    run_lazy_loading_demo()

    print("\n========== EAGER LOADING ==========")
    run_eager_loading_demo()

    run_orm_concepts_demo()
