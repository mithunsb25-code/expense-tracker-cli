# Expense Tracker CLI

## Project Overview

The Expense Tracker CLI is a Python command-line application designed to record, manage, search, and analyze personal expenses.

The application uses **PostgreSQL** as its operational database and **SQLAlchemy ORM** to interact with database records. It also supports importing and exporting expense records through JSON files.

The project demonstrates relational database management, ORM-based application development, data validation, transaction handling, database migrations, automated testing, and query optimization.

## Technologies Used

- Python 3.13
- PostgreSQL 18
- SQLAlchemy ORM 2.x
- Alembic
- pg8000
- pytest
- python-dotenv
- JSON

## Key Features

### Expense Management

- Add new expenses.
- View all expenses.
- Search expenses by description.
- Edit existing expenses.
- Delete expenses with confirmation.
- Calculate total expenses.
- Generate category-wise expense summaries.

### Data Validation

- Reject zero and negative expense amounts.
- Use Python `Decimal` for monetary calculations.
- Enforce PostgreSQL `NUMERIC(12,2)` for expense amounts.
- Validate dates, descriptions, and categories.
- Provide readable error messages.

### Database Management

- PostgreSQL as the primary operational storage.
- SQLAlchemy ORM models for `Category` and `Expense`.
- Foreign-key relationships between categories and expenses.
- Database constraints to protect data integrity.
- Alembic migrations for version-controlled schema changes.
- Transaction management and rollback on failed operations.
- Short-lived database sessions.

### JSON Import and Export

- Import expenses from JSON files.
- Export database expenses to JSON files.
- Preserve original source IDs and export UUIDs.
- Skip duplicate records during repeated imports.
- Roll back an entire import batch when a record is invalid.

JSON is used only for data exchange, not as the operational storage system.

## Project Structure

```text
expense_tracker_cli/
|
|-- app/
|   |-- __init__.py
|   |-- database.py
|   |-- models.py
|   |-- services.py
|   |-- import_export.py
|
|-- exports/
|   |-- sample_expenses.json
|   |-- expenses_export.json
|   |-- invalid_batch.json
|
|-- migrations/
|   |-- env.py
|   |-- README
|   |-- script.py.mako
|   |-- versions/
|       |-- 1250ada61cb7_create_initial_expense_tracker_schema.py
|       |-- f855499ef8c8_placeholder_revision.py
|       |-- f904dad47165_enforce_positive_expense_amounts.py
|       |-- 7af5723124d5_add_source_id_to_expenses.py
|       |-- df9fc269d4ac_add_export_id_to_expenses.py
|
|-- tests/
|   |-- __init__.py
|   |-- test_services.py
|   |-- test_import_export.py
|
|-- main.py
|-- orm_loading_demo.py
|-- alembic.ini
|-- requirements.txt
|-- .gitignore
|-- README.md
```

**Note:** The `.env` file and `.venv` directory are intentionally excluded from version control because they contain local configuration and environment-specific files. Python cache directories are also excluded.

## Database Design

The application uses two main tables.

### Categories

Stores expense category information.

- `category_id`: Primary key.
- `name`: Unique category name.

### Expenses

Stores individual expense transactions.

- `expense_id`: Primary key.
- `source_id`: Original imported record ID, when available.
- `export_id`: Unique UUID for identifying exported records.
- `category_id`: Foreign key referencing Categories.
- `amount`: Expense amount stored as `NUMERIC(12,2)`.
- `expense_date`: Date of the expense.
- `description`: Expense description.

The relationship between Category and Expense is one-to-many: one category can contain multiple expenses.

## Installation and Setup

### 1. Clone or Download the Project

Open the project directory in a terminal.

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

### 3. Activate the Virtual Environment

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 5. Configure PostgreSQL

Create a PostgreSQL database named:

```text
cli_expenses
```

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=cli_expenses
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
```

Replace the password placeholder with your local PostgreSQL password.

**Security:** Never commit the `.env` file or expose database credentials on GitHub.

### 6. Apply Database Migrations

```powershell
alembic upgrade head
```

This applies all pending migrations and creates or updates the database schema.

### 7. Run the Application

```powershell
python main.py
```

## Running Tests

Run the complete test suite:

```powershell
pytest -v
```

The automated tests cover:

- Expense listing and searching.
- Total expense calculations.
- Rejection of zero and negative amounts.
- Missing category validation.
- Database constraint enforcement.
- Transaction rollback.
- Persistence across database sessions.
- Editing and deleting expenses.
- Category summaries compared with direct SQL aggregation.
- SQL injection-like input handling.
- JSON import duplicate handling.
- Import transaction rollback.

## ORM Performance Demonstration

Run:

```powershell
python orm_loading_demo.py
```

This demonstration compares lazy loading and eager loading using SQLAlchemy.

It illustrates the N+1 query problem and how `joinedload()` reduces unnecessary database queries when retrieving expenses with their categories.

**Observed query results for the current dataset:**

| Loading method | SQL queries |
|---|---:|
| Lazy loading | 3 |
| Eager loading with `joinedload()` | 1 |

Lazy loading executes one query to retrieve expenses and additional queries to retrieve their categories. Eager loading retrieves expenses and their related categories in one query.

## Database Migration Commands

Generate a migration after changing ORM models:

```powershell
alembic revision --autogenerate -m "describe your change"
```

Apply migrations:

```powershell
alembic upgrade head
```

Check the current migration:

```powershell
alembic current
```

View the migration history:

```powershell
alembic history
```

The migration history includes:

1. Initial expense tracker schema creation.
2. Placeholder revision (no schema changes).
3. Positive expense amount constraint.
4. Source ID addition.
5. Export UUID addition.

## Learning Outcomes

This project demonstrates practical experience with:

- Python application development.
- SQLAlchemy ORM and relational data modelling.
- PostgreSQL database integration.
- Decimal-based financial calculations.
- Data validation and exception handling.
- Database transactions and rollback.
- Alembic schema migrations.
- JSON import/export workflows.
- Automated testing with pytest.
- SQL query optimization and relationship loading.

## Future Improvements

- Add monthly and yearly expense reports.
- Support configurable date-range filtering.
- Add budget tracking and spending limits.
- Introduce user authentication and authorization.
- Develop a graphical interface or web application.

## Project Status

The core CLI functionality, PostgreSQL integration, SQLAlchemy ORM operations, Alembic migrations, JSON import/export, automated tests, and ORM performance demonstration have been implemented.

The application has been manually tested, and the migration history has been verified. Final project verification and submission preparation are in progress.