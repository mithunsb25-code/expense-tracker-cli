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
- Validate imported records before inserting them into the database.

### Database Management

- PostgreSQL as the primary operational storage.
- SQLAlchemy ORM models for `Category` and `Expense`.
- Foreign-key relationships between categories and expenses.
- Database constraints to protect data integrity.
- Alembic migrations for version-controlled schema changes.
- Transaction management and rollback on failed operations.
- Short-lived database sessions.
- Database-level protection for imported source record identifiers.

### JSON Import and Export

- Import expenses from JSON files.
- Export database expenses to JSON files.
- Preserve original source record keys and export UUIDs.
- Generate fallback source keys for imported records without source IDs.
- Skip identical duplicate records during repeated imports.
- Detect conflicting records with the same source key.
- Validate the complete import batch before inserting records.
- Roll back an entire import batch when a record is invalid.
- Reconcile imported, skipped, and imported-total values.

JSON is used only for data exchange, not as the operational storage system.

## Project Structure

```text
expense_tracker_cli/
|-- app/
|   |-- __init__.py
|   |-- database.py
|   |-- models.py
|   |-- services.py
|   |-- import_export.py
|-- exports/
|   |-- sample_expenses.json
|   |-- expenses_export.json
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
|       |-- a94c3c11b886_rename_source_id_to_source_record_key.py
|       |-- 2a17f13023f6_protect_source_record_key.py
|-- tests/
|   |-- __init__.py
|   |-- test_services.py
|   |-- test_import_export.py
|-- main.py
|-- orm_loading_demo.py
|-- alembic.ini
|-- requirements.txt
|-- .gitignore
|-- .env.example
|-- README.md
```

**Note:** The `.env` file and `.venv` directory are intentionally excluded from version control because they contain local configuration and environment-specific files. Python cache directories and database backup files are also excluded.

## Database Design

The application uses two main tables.

### Categories

Stores expense category information.

- `category_id`: Auto-generated primary key.
- `name`: Unique category name.

### Expenses

Stores individual expense transactions.

- `expense_id`: Auto-generated primary key.
- `source_record_key`: Unique identifier for an imported source record. Nullable for native CLI records.
- `export_id`: Unique UUID used to identify records during export and re-import.
- `category_id`: Foreign key referencing Categories.
- `amount`: Expense amount stored as `NUMERIC(12,2)`.
- `expense_date`: Date of the expense.
- `description`: Expense description.

The relationship between Category and Expense is one-to-many: one category can contain multiple expenses.

### Source Record Integrity

- Imported records receive a unique `source_record_key`.
- Native CLI records can have a `NULL` source record key.
- Once assigned, a source record key cannot be changed or cleared.
- A PostgreSQL trigger named `trg_protect_source_record_key` enforces this immutability rule.
- The database allows an initially NULL source key to be assigned later.
- Duplicate imports are handled using source record keys and export UUIDs.

### Import Validation and Duplicate Handling

The import process follows a validation-first approach.

1. Read and validate the JSON file.
2. Verify required fields and data types.
3. Validate monetary amounts, dates, descriptions, source keys, and export UUIDs.
4. Normalize category names when matching existing categories.
5. Identify identical duplicate records and skip them.
6. Reject conflicting records that reuse an existing source key with different content.
7. Insert valid records inside a database transaction.
8. Roll back the batch if an insertion fails.

If an imported record has no source ID, the application generates a fallback source key using a SHA-256 checksum of the input file and the record position. This supports repeat-import detection for the same unchanged file.

If the expense date is missing, null, or empty, the application uses the current date. Supplied valid ISO dates are preserved, while invalid date values are rejected.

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

### 5. Configure Environment Variables

Create a local `.env` file from the supplied template:

```powershell
Copy-Item .env.example .env
```

Open `.env` and update the PostgreSQL credentials:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=cli_expenses
DB_USER=your_postgresql_username
DB_PASSWORD=your_postgresql_password
```

Replace the username and password placeholders with your local PostgreSQL credentials.

**Security:** Never commit the `.env` file or expose database credentials on GitHub. The `.env.example` file contains placeholders and can safely be committed.

### 6. Configure PostgreSQL

Create a PostgreSQL database named:

```text
cli_expenses
```

### 7. Apply Database Migrations

```powershell
alembic upgrade head
```

This applies all pending migrations and creates or updates the database schema.

### 8. Run the Application

```powershell
python main.py
```

## Running Tests

Run the complete test suite:

```powershell
pytest -v
```

**Latest verified result: 21 tests passed in 1.00 second.**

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
- Conflicting duplicate source keys.
- Duplicate export UUID handling.
- Duplicate export UUID with a different source key.
- Same source key with a different export UUID.
- Missing expense date fallback.
- Checksum-based fallback when source IDs are missing.
- Import transaction rollback.

### Test Results

| Test module | Tests passed |
|---|---:|
| `test_import_export.py` | 8 |
| `test_services.py` | 13 |
| **Total** | **21** |

## ORM Performance Demonstration

Run:

```powershell
python orm_loading_demo.py
```

This demonstration compares lazy loading and eager loading using SQLAlchemy.

It illustrates the N+1 query problem and how `joinedload()` reduces unnecessary database queries when retrieving expenses with their categories.

**Observed query results for the tested dataset:**

| Loading method | SQL queries |
|---|---:|
| Lazy loading | 3 |
| Eager loading with `joinedload()` | 1 |

Lazy loading executes one query to retrieve expenses and additional queries to retrieve their categories. Eager loading retrieves expenses and their related categories in one query.

### Identity Map

SQLAlchemy's Identity Map maintains one Python object for each database identity within a session.

The demonstration retrieves the same expense twice using `session.get()`.

The result verifies that both references point to the same Python object:

```python
first_expense is second_expense
```

Expected result:

```text
True
```

### Unit of Work

The Unit of Work tracks changes made to ORM objects during a session.

When a new expense is added to a session, SQLAlchemy tracks the pending object and sends the required INSERT statement when `flush()` is called.

The demonstration shows how SQLAlchemy manages these changes before the transaction is committed.

### ORM Object States

The demonstration covers the main SQLAlchemy ORM object states:

- **Transient:** An object created in Python but not yet added to a session.
- **Pending:** An object added to a session but not yet flushed.
- **Persistent:** An object associated with a session and represented in the database transaction.
- **Detached:** An object removed from its session while retaining its previously loaded attributes.

### Flush, Commit, and Rollback

The demonstration uses `session.flush()` to send a pending INSERT statement to PostgreSQL without committing the transaction.

It then rolls back the transaction.

The temporary demonstration record is not permanently saved in the database.

This illustrates the difference between flushing changes to the database transaction and committing those changes permanently.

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
6. Rename source ID to `source_record_key`.
7. Protect `source_record_key` against modification after assignment.

The latest verified migration revision is:

```text
2a17f13023f6
```

The source-key protection migration creates a PostgreSQL function and trigger to prevent changing or clearing an already assigned source record key.

### Migration Verification

The migration workflow was verified using a separate PostgreSQL test database named `cli_expenses_migration_test`.

The database was checked for:

- Successful application of all migrations through revision `2a17f13023f6`.
- Creation of the `categories` and `expenses` tables.
- Creation of primary-key, foreign-key, unique, and check constraints.
- Installation of the `trg_protect_source_record_key` PostgreSQL trigger.

The current verification results are:

| Verification | Result |
|---|---:|
| Total expense records | 0 |
| Imported records | 0 |
| Native CLI records | 0 |
| Total expense amount | 0.00 |
| Current Alembic revision | `2a17f13023f6` |

#### Fresh Database Migration Test

A separate fresh-database migration test was performed using a newly created PostgreSQL database named `cli_expenses_fresh_migration_check`.

The database was confirmed to be newly created and empty before running the migrations.

All seven Alembic migrations were successfully applied from the base revision using:

```powershell
$env:DB_NAME = "cli_expenses_fresh_migration_check"
alembic upgrade head
Remove-Item Env:DB_NAME
```

Verification results:

| Verification | Result |
|---|---:|
| Database created from scratch | Yes |
| Migrations successfully applied | 7 |
| Current Alembic revision | `2a17f13023f6` |
| Tables created | 3 |
| Expense records after migration | 0 |

The resulting tables were `alembic_version`, `categories`, and `expenses`.

This confirms that the complete migration chain can build the database schema from an empty PostgreSQL database without relying on an existing schema or expense records.

### Main Database Verification

The main PostgreSQL database, `cli_expenses`, was separately verified.

The latest direct database inspection confirmed:

| Verification | Result |
|---|---:|
| Total expense records | 30 |
| Current Alembic revision | `2a17f13023f6` |

The main database, the existing migration test database, and the fresh migration verification database are separate PostgreSQL environments.

The source-key protection trigger was tested against the main database. An attempted modification of an existing imported source key was rejected by PostgreSQL, and the original source keys remained unchanged.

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
- Duplicate detection and import reconciliation.
- Database-level data integrity using triggers.
- Automated testing with pytest.
- SQL query optimization and relationship loading.
- SQLAlchemy Identity Map and Unit of Work.
- ORM object lifecycle and session management.
- Lazy loading and eager loading.

## Future Improvements

- Add monthly and yearly expense reports.
- Support configurable date-range filtering.
- Add budget tracking and spending limits.
- Introduce user authentication and authorization.
- Develop a graphical interface or web application.

## Project Status

The core CLI functionality, PostgreSQL integration, SQLAlchemy ORM operations, Alembic migrations, JSON import/export, automated tests, and ORM performance demonstration have been implemented.

The latest migration protecting imported source record keys has been applied and verified on the main database. An attempted modification of an existing imported source key was correctly rejected by the PostgreSQL trigger, and the original source keys remained unchanged.

The complete automated test suite currently passes all 21 tests.

Fresh-database migration verification has also been completed successfully, with all seven migrations applied from the base revision.

Final project verification and submission preparation are in progress.