# Insurance Claims Management (SQL + Python)

A menu-driven Python console app to manage insurance claims stored in SQL Server.

## Features

- View all claims
- Claims summary and dashboard metrics
- Filter and search claims
- Add claim with input validation
- Update claim status and amounts
- Delete claim (with duplicate-safe flow)
- Soft delete and restore claims
- Find duplicate `policy_id` values
- Bulk import claims from CSV
- Bulk update claim status
- Audit logging for key status actions

## Project Structure

- `app.py` - Main CLI menu loop and user interaction
- `database.py` - SQL Server connection helper
- `claims_service.py` - CRUD, validation, import, bulk updates, audit logic
- `analytics.py` - Summary/reporting operations using pandas + SQLAlchemy
- `claims_report.csv` - Sample/default import file
- `audit_log.csv` - Generated audit trail file

## Requirements

- Python 3.9+
- SQL Server (local `SQLEXPRESS` in current config)
- Windows with SQL Server ODBC driver

Python packages:

- `pyodbc`
- `sqlalchemy`
- `pandas`

## Setup

1. Create and activate virtual environment (already used in this workspace):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
.venv\Scripts\python.exe -m pip install pyodbc sqlalchemy pandas
```

3. Update DB connection if needed in `database.py`:

- Server: `localhost\\SQLEXPRESS`
- Database: `InsuranceDB`
- Auth: `Trusted_Connection=yes`

4. Run app:

```powershell
.venv\Scripts\python.exe app.py
```

## Database Table (Expected)

The app expects table `dbo.Claims` with columns:

- `policy_id` (int)
- `customer_name` (text)
- `policy_type` (text)
- `premium` (numeric)
- `claim_amount` (numeric)
- `recovery_amount` (numeric)
- `claim_status` (text)

Allowed statuses in app logic:

- `Approved`
- `Pending`
- `Rejected`
- `Deleted`

## Menu Operations

From `app.py`:

- `1` View claims
- `2` Claims summary
- `3` Filter by status
- `4` Add claim
- `5` View claim by ID
- `6` Update claim status
- `7` Delete claim (handles duplicate IDs with extra prompt)
- `8` Status-wise counts
- `9` Top claims
- `10` Show duplicate policy IDs
- `11` Flag claims where `claim_amount < recovery_amount`
- `12` Search by customer name
- `13` Search by policy type
- `15` Update claim amounts
- `16` Soft delete claim (`claim_status -> Deleted`)
- `17` Restore deleted claim
- `18` Bulk import from CSV
- `19` Bulk status update
- `20` Dashboard metrics
- `0` Exit

> Note: Option `14` is currently not assigned.

## Bulk Import (Option 18)

`bulk_import_claims_from_csv(file_path)`:

- Reads CSV via pandas
- Validates required columns
- Normalizes status (`title()`)
- Skips duplicates by `policy_id`
- Skips invalid rows (negative amounts/invalid status)
- Prints final counts:
  - `Inserted rows: X`
  - `Skipped rows: Y`

### Why `Inserted rows` can be 0

If CSV records already exist in DB (`policy_id` already present), all rows are skipped.

## Soft Delete vs Hard Delete

- **Delete claim (option 7)**: physically removes one row (`DELETE TOP (1)`)
- **Soft delete (option 16)**: keeps row, sets `claim_status='Deleted'`
- **Restore (option 17)**: changes `Deleted` back to valid active status

## Audit Log

`audit_log.csv` is appended for:

- Status update
- Soft delete
- Restore
- Bulk status updates

Columns:

- `timestamp`, `action`, `policy_id`, `old_status`, `new_status`, `remarks`

## Quick Demo Flow

Use this sequence for a quick end-to-end check:

1. Run app:

```powershell
.venv\Scripts\python.exe app.py
```

2. Choose `4` (Add claim)
   - Example values:
     - `policy_id`: `9001`
     - `customer_name`: `Demo User`
     - `policy_type`: `Auto`
     - `premium`: `12000`
     - `claim_amount`: `2500`
     - `recovery_amount`: `300`
     - `claim_status`: `Pending`

3. Choose `5` and enter `9001` to verify inserted row.

4. Choose `6` and update status to `Approved`.

5. Choose `16` (Soft delete) for `9001`.

6. Choose `17` and restore `9001` to `Pending`.

7. Choose `19` with IDs `9001` and status `Rejected`.

8. Choose `20` to view dashboard metrics.

9. Choose `0` to exit.

Optional cleanup:

- Choose `7` and delete `9001`.

## Troubleshooting

### 1) `claims_report.csv` not found

- Ensure file exists in project root
- Option 18 supports fallback to `claims_repor.csv` if available

### 2) ODBC / SQL connection errors

- Verify SQL Server instance name
- Ensure SQL Server service is running
- Confirm ODBC driver installed
- Confirm database `InsuranceDB` and table `dbo.Claims` exist

### 3) Import inserts 0 rows

- Likely all `policy_id` values in CSV already exist in DB

### 4) `app.py` exits unexpectedly

- Current menu is loop-based; choose `0` to exit
- Invalid numeric input can still raise parsing errors (can be improved with try/except)

## Future Improvements

- Add option `14` (reserved)
- Add input `try/except` for all numeric fields
- Add per-row error report file for CSV import
- Add date-based filtering (if date column exists)
- Convert prints to tabular formatted output
