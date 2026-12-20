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
- Missing expense date fallback.
- Import transaction rollback.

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

The demonstration retrieves the same expense twice within one SQLAlchemy session.

Both references point to the same Python object:

```python
first_expense is second_expense
```

Observed result:

```text
Same Python object: True
```

This demonstrates SQLAlchemy's Identity Map, which maintains one object instance for a particular database identity within a session.

### Unit of Work

SQLAlchemy's Unit of Work tracks changes made to ORM objects within a session.

The demonstration creates a temporary expense, adds it to the session, and calls `flush()`.

SQLAlchemy detects the pending change and sends the corresponding INSERT statement to PostgreSQL.

### ORM Object States

The demonstration verifies four SQLAlchemy ORM object states:

| Object state | Demonstration |
|---|---|
| Transient | A newly created expense object outside a session |
| Pending | An expense object added to the session |
| Persistent | The expense after `flush()` |
| Detached | An existing expense object removed from the session using `expunge()` |

Observed results:

```text
Transient: True
Pending: True
Persistent: True
Detached: True
```

### Flush, Commit, and Rollback

The demonstration uses `flush()` to send the temporary expense INSERT statement to PostgreSQL without committing the transaction.

A generated expense ID was returned, confirming that the INSERT had been sent to the database.

The transaction was subsequently rolled back.

A separate database query confirmed that no temporary demonstration record remained.

This demonstrates the distinction between:

- `flush()`: Sends pending SQL changes to the database within the current transaction.
- `commit()`: Commits the current transaction permanently.
- `rollback()`: Cancels uncommitted transaction changes.

**Important:** The ORM demonstration uses rollback rather than committing its temporary expense, so it does not permanently add a demonstration record.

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

The test database was checked for:

- Successful application of all migrations through revision `2a17f13023f6`.
- Creation of the `categories` and `expenses` tables.
- Creation of primary-key, foreign-key, unique, and check constraints.
- Installation of the `trg_protect_source_record_key` PostgreSQL trigger.
- Presence of expense records after migration.

The previously recorded migration test database verification returned:

| Verification | Result |
|---|---:|
| Total expense records | 15 |
| Imported records | 3 |
| Native CLI records | 12 |
| Total expense amount | 3,823.25 |
| Current Alembic revision | `2a17f13023f6` |

### Main Database Verification

The latest main database inspection returned:

| Verification | Result |
|---|---:|
| Total expense records | 18 |
| Imported records | 3 |
| Native CLI records | 15 |
| Total expense amount | 4,573.75 |
| Current Alembic revision | `2a17f13023f6` |

The migration test database figures above are a previously verified test snapshot. The main database figures reflect a later inspection. These are separate verification results and are not presented as matching database totals.

The main database also verified that:

- Imported source record keys remained unchanged after an attempted modification.
- The PostgreSQL trigger rejected modification of an assigned source key.
- The temporary ORM demonstration record was rolled back and was not permanently stored.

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
- Flush, commit, and rollback behaviour.

## Future Improvements

- Add monthly and yearly expense reports.
- Support configurable date-range filtering.
- Add budget tracking and spending limits.
- Introduce user authentication and authorization.
- Develop a graphical interface or web application.

## Project Status

The core CLI functionality, PostgreSQL integration, SQLAlchemy ORM operations, Alembic migrations, JSON import/export, automated tests, and ORM performance and concepts demonstrations have been implemented.

The latest migration protecting imported source record keys has been applied and verified on the main database. An attempted modification of an existing imported source key was correctly rejected by the PostgreSQL trigger, and the original source keys remained unchanged.

The ORM demonstration verified Identity Map behaviour, Unit of Work, object states, lazy and eager loading, and transaction rollback.

Final project verification and submission preparation are in progress.