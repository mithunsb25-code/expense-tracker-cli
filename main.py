
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Category

from app.services import (
    add_category,
    add_expense,
    list_expenses,
    search_expenses,
    edit_expense,
    delete_expense,
    get_total_expenses,
    get_category_summary,
)

from app.import_export import (
    import_expenses_from_json,
    export_expenses_to_json,
)


# Project directories
EXPORTS_DIR = Path(__file__).parent / "exports"

DEFAULT_IMPORT_FILE = EXPORTS_DIR / "sample_expenses.json"
DEFAULT_EXPORT_FILE = EXPORTS_DIR / "expenses_export.json"


def display_menu():
    print("\n========== EXPENSE TRACKER ==========")
    print("1. Add Expense")
    print("2. List Expenses")
    print("3. Search Expenses")
    print("4. Edit Expense")
    print("5. Delete Expense")
    print("6. View Total Expenses")
    print("7. View Category Summary")
    print("8. Import Expenses from JSON")
    print("9. Export Expenses to JSON")
    print("10. Exit")


# --------------------------------------------------
# OPTION 1: ADD EXPENSE
# --------------------------------------------------

def handle_add_expense():
    print("\n========== ADD EXPENSE ==========")

    try:
        with SessionLocal() as session:
            categories = session.scalars(
                select(Category).order_by(Category.name)
            ).all()

            for category in categories:
                print(f"{category.category_id}. {category.name}")

        print("\n0. Create a new category")

        category_choice = input(
            "\nEnter category ID (or 0 for new category): "
        ).strip()

        if category_choice == "0":
            category_name = input("Enter new category name: ")
            category = add_category(category_name)
            category_id = category.category_id

            print(f"Category '{category.name}' created.")

        else:
            category_id = int(category_choice)

        amount = Decimal(
            input("Enter expense amount: ").strip()
        )

        expense_date = date.fromisoformat(
            input("Enter expense date (YYYY-MM-DD): ").strip()
        )

        description = input("Enter description: ")

        expense = add_expense(
            category_id=category_id,
            amount=amount,
            expense_date=expense_date,
            description=description
        )

        print("\nExpense added successfully!")
        print(f"Expense ID: {expense.expense_id}")
        print(f"Category ID: {expense.category_id}")
        print(f"Amount: {expense.amount:.2f}")
        print(f"Date: {expense.expense_date}")
        print(f"Description: {expense.description}")

    except (ValueError, InvalidOperation) as error:
        print(f"\nError: {error}")


# --------------------------------------------------
# OPTION 2: LIST EXPENSES
# --------------------------------------------------

def handle_list_expenses():
    print("\n========== ALL EXPENSES ==========")

    expenses = list_expenses()

    if not expenses:
        print("No expenses found.")
        return

    for expense in expenses:
        print("-" * 40)
        print(f"Expense ID: {expense.expense_id}")
        print(f"Category ID: {expense.category_id}")
        print(f"Amount: {expense.amount:.2f}")
        print(f"Date: {expense.expense_date}")
        print(f"Description: {expense.description}")

    print("-" * 40)
    print(f"Total records: {len(expenses)}")


# --------------------------------------------------
# OPTION 3: SEARCH EXPENSES
# --------------------------------------------------

def handle_search_expenses():
    print("\n========== SEARCH EXPENSES ==========")

    keyword = input(
        "Enter a description keyword to search: "
    ).strip()

    try:
        expenses = search_expenses(keyword)

        if not expenses:
            print("\nNo matching expenses found.")
            return

        print(f"\nFound {len(expenses)} matching expense(s):")

        for expense in expenses:
            print("-" * 40)
            print(f"Expense ID: {expense.expense_id}")
            print(f"Category ID: {expense.category_id}")
            print(f"Amount: {expense.amount:.2f}")
            print(f"Date: {expense.expense_date}")
            print(f"Description: {expense.description}")

        print("-" * 40)

    except ValueError as error:
        print(f"\nError: {error}")


# --------------------------------------------------
# OPTION 4: EDIT EXPENSE
# --------------------------------------------------

def handle_edit_expense():
    print("\n========== EDIT EXPENSE ==========")

    try:
        expense_id = int(
            input("Enter Expense ID to edit: ").strip()
        )

        print("\nLeave a field blank to keep its current value.")
        print("\nAvailable categories:")

        with SessionLocal() as session:
            categories = session.scalars(
                select(Category).order_by(Category.name)
            ).all()

            for category in categories:
                print(f"{category.category_id}. {category.name}")

        amount_input = input(
            "\nEnter new amount: "
        ).strip()

        date_input = input(
            "Enter new date (YYYY-MM-DD): "
        ).strip()

        description_input = input(
            "Enter new description: "
        ).strip()

        category_input = input(
            "Enter new category ID: "
        ).strip()

        new_amount = (
            Decimal(amount_input) if amount_input else None
        )

        new_date = (
            date.fromisoformat(date_input) if date_input else None
        )

        new_description = (
            description_input if description_input else None
        )

        new_category_id = (
            int(category_input) if category_input else None
        )

        expense = edit_expense(
            expense_id=expense_id,
            amount=new_amount,
            expense_date=new_date,
            description=new_description,
            category_id=new_category_id
        )

        print("\nExpense updated successfully!")
        print(f"Expense ID: {expense.expense_id}")
        print(f"Category ID: {expense.category_id}")
        print(f"Amount: {expense.amount:.2f}")
        print(f"Date: {expense.expense_date}")
        print(f"Description: {expense.description}")

    except (ValueError, InvalidOperation) as error:
        print(f"\nError: {error}")


# --------------------------------------------------
# OPTION 5: DELETE EXPENSE
# --------------------------------------------------

def handle_delete_expense():
    print("\n========== DELETE EXPENSE ==========")

    try:
        expense_id = int(
            input("Enter Expense ID to delete: ").strip()
        )

        confirmation = input(
            f"Are you sure you want to delete expense {expense_id}? (yes/no): "
        ).strip().lower()

        if confirmation != "yes":
            print("\nDeletion cancelled.")
            return

        deleted = delete_expense(expense_id)

        if deleted:
            print(f"\nExpense {expense_id} deleted successfully!")
        else:
            print(f"\nExpense {expense_id} was not found.")

    except ValueError as error:
        print(f"\nError: {error}")


# --------------------------------------------------
# OPTION 6: TOTAL EXPENSES
# --------------------------------------------------

def handle_total_expenses():
    print("\n========== TOTAL EXPENSES ==========")

    try:
        total = get_total_expenses()

        print(f"\nTotal Expenses: {total:.2f}")

    except Exception as error:
        print(f"\nUnable to calculate total expenses: {error}")


# --------------------------------------------------
# OPTION 7: CATEGORY SUMMARY
# --------------------------------------------------

def handle_category_summary():
    print("\n========== CATEGORY SUMMARY ==========")

    try:
        summary = get_category_summary()

        if not summary:
            print("No expense records available for category summary.")
            return

        grand_total = Decimal("0.00")

        print("\n{:<25} {:>15}".format("CATEGORY", "TOTAL"))
        print("-" * 42)

        for row in summary:
            category_name = row.name
            category_total = row.total

            grand_total += category_total

            print(
                "{:<25} {:>15.2f}".format(
                    category_name,
                    category_total
                )
            )

        print("-" * 42)
        print("{:<25} {:>15.2f}".format("GRAND TOTAL", grand_total))

    except Exception as error:
        print(f"\nUnable to generate category summary: {error}")


# --------------------------------------------------
# OPTION 8: IMPORT EXPENSES FROM JSON
# --------------------------------------------------

def handle_import_expenses():
    print("\n========== IMPORT EXPENSES FROM JSON ==========")

    print(f"\nDefault import file: {DEFAULT_IMPORT_FILE}")

    file_input = input(
        "Enter JSON file path (press Enter for default): "
    ).strip()

    file_path = (
        Path(file_input)
        if file_input
        else DEFAULT_IMPORT_FILE
    )

    try:
        result = import_expenses_from_json(file_path)

        print("\nImport completed successfully!")
        print(f"Imported records: {result['imported_count']}")
        print(f"Skipped records: {result['skipped_count']}")
        print(f"Imported total: {result['imported_total']:.2f}")

    except (ValueError, OSError) as error:
        print(f"\nImport failed: {error}")


# --------------------------------------------------
# OPTION 9: EXPORT EXPENSES TO JSON
# --------------------------------------------------

def handle_export_expenses():
    print("\n========== EXPORT EXPENSES TO JSON ==========")

    print(f"\nDefault export file: {DEFAULT_EXPORT_FILE}")

    file_input = input(
        "Enter destination file path (press Enter for default): "
    ).strip()

    file_path = (
        Path(file_input)
        if file_input
        else DEFAULT_EXPORT_FILE
    )

    try:
        exported_count = export_expenses_to_json(file_path)

        print("\nExport completed successfully!")
        print(f"Exported records: {exported_count}")
        print(f"Export file: {file_path}")

    except (ValueError, OSError) as error:
        print(f"\nExport failed: {error}")


# --------------------------------------------------
# MAIN MENU
# --------------------------------------------------

def main():
    while True:
        display_menu()

        choice = input(
            "\nEnter your choice (1-10): "
        ).strip()

        if choice == "1":
            handle_add_expense()

        elif choice == "2":
            handle_list_expenses()

        elif choice == "3":
            handle_search_expenses()

        elif choice == "4":
            handle_edit_expense()

        elif choice == "5":
            handle_delete_expense()

        elif choice == "6":
            handle_total_expenses()

        elif choice == "7":
            handle_category_summary()

        elif choice == "8":
            handle_import_expenses()

        elif choice == "9":
            handle_export_expenses()

        elif choice == "10":
            print("\nThank you for using Expense Tracker!")
            break

        else:
            print("\nInvalid choice. Please enter a number from 1 to 10.")


if __name__ == "__main__":
    main()
