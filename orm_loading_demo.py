
from sqlalchemy import event, select
from sqlalchemy.orm import joinedload

from app.database import engine, SessionLocal
from app.models import Expense


query_count = 0


def count_queries(
    conn,
    cursor,
    statement,
    parameters,
    context,
    executemany
):
    global query_count
    query_count += 1


def run_lazy_loading_demo():
    global query_count
    query_count = 0

    event.listen(
        engine,
        "before_cursor_execute",
        count_queries
    )

    try:
        with SessionLocal() as session:
            expenses = session.scalars(
                select(Expense)
            ).all()

            for expense in expenses:
                print(
                    expense.description,
                    "-",
                    expense.category.name
                )

        print("\nLazy loading SQL queries:", query_count)

    finally:
        event.remove(
            engine,
            "before_cursor_execute",
            count_queries
        )


def run_eager_loading_demo():
    global query_count
    query_count = 0

    event.listen(
        engine,
        "before_cursor_execute",
        count_queries
    )

    try:
        with SessionLocal() as session:
            expenses = session.scalars(
                select(Expense).options(
                    joinedload(Expense.category)
                )
            ).all()

            for expense in expenses:
                print(
                    expense.description,
                    "-",
                    expense.category.name
                )

        print("\nEager loading SQL queries:", query_count)

    finally:
        event.remove(
            engine,
            "before_cursor_execute",
            count_queries
        )


if __name__ == "__main__":
    print("\n========== LAZY LOADING ==========")
    run_lazy_loading_demo()

    print("\n========== EAGER LOADING ==========")
    run_eager_loading_demo()
