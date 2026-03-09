from database import get_connection
import pandas as pd
from datetime import datetime
from pathlib import Path


ALLOWED_STATUSES = {"Approved", "Pending", "Rejected", "Deleted"}
AUDIT_LOG_FILE = Path("audit_log.csv")


def append_audit_log(action, policy_id, old_status, new_status, remarks=""):

    row = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "action": action,
        "policy_id": policy_id,
        "old_status": old_status,
        "new_status": new_status,
        "remarks": remarks
    }

    if AUDIT_LOG_FILE.exists():
        df = pd.read_csv(AUDIT_LOG_FILE)
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    else:
        df = pd.DataFrame([row])

    df.to_csv(AUDIT_LOG_FILE, index=False)


def validate_claim_values(premium, claim_amount, recovery_amount, claim_status):

    if premium < 0 or claim_amount < 0 or recovery_amount < 0:
        return False, "Amounts cannot be negative"

    normalized_status = claim_status.strip().title()
    if normalized_status not in ALLOWED_STATUSES:
        return False, "Invalid claim status"

    return True, ""

def get_all_claims():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM dbo.Claims")

    rows = cursor.fetchall()

    for row in rows:
        print(row)

    conn.close()

def get_claims_by_status(status):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT *
    FROM dbo.Claims
    WHERE claim_status = ?
    """

    cursor.execute(query,status)

    rows = cursor.fetchall()

    for row in rows:
        print(row)

    conn.close()

def add_claim(policy_id,customer_name,policy_type,premium,claim_amount,recovery_amount,claim_status):

    normalized_status = claim_status.strip().title()
    is_valid, message = validate_claim_values(premium, claim_amount, recovery_amount, normalized_status)

    if not is_valid:
        print(message)
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    INSERT INTO dbo.Claims(policy_id,customer_name,policy_type,premium,claim_amount,recovery_amount,claim_status)
    VALUES(?,?,?,?,?,?,?)
    """,
    policy_id,customer_name,policy_type,premium,claim_amount,recovery_amount,normalized_status
    )

    conn.commit()
    conn.close()


def get_claim_by_id(policy_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    SELECT *
    FROM dbo.Claims
    WHERE policy_id = ?
    """,
    policy_id
    )

    row = cursor.fetchone()
    conn.close()

    if row:
        print(row)
    else:
        print("No claim found")


def update_claim_status(policy_id, claim_status):

    normalized_status = claim_status.strip().title()
    if normalized_status not in ALLOWED_STATUSES:
        print("Invalid claim status")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    SELECT TOP (1) claim_status
    FROM dbo.Claims
    WHERE policy_id = ?
    """,
    policy_id
    )

    existing_row = cursor.fetchone()

    if not existing_row:
        conn.close()
        print("No claim found")
        return

    old_status = existing_row[0]

    cursor.execute(
    """
    UPDATE dbo.Claims
    SET claim_status = ?
    WHERE policy_id = ?
    """,
    normalized_status, policy_id
    )

    conn.commit()
    updated_rows = cursor.rowcount
    conn.close()

    if updated_rows > 0:
        append_audit_log("UPDATE_STATUS", policy_id, old_status, normalized_status)
        print("Claim status updated successfully")
    else:
        print("No claim found")


def delete_claim(policy_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    DELETE TOP (1) FROM dbo.Claims
    WHERE policy_id = ?
    """,
    policy_id
    )

    conn.commit()
    deleted_rows = cursor.rowcount
    conn.close()

    if deleted_rows > 0:
        print("Claim deleted successfully")
    else:
        print("No claim found")


def soft_delete_claim(policy_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    SELECT TOP (1) claim_status
    FROM dbo.Claims
    WHERE policy_id = ?
    """,
    policy_id
    )

    existing_row = cursor.fetchone()
    if not existing_row:
        conn.close()
        print("No claim found")
        return

    old_status = existing_row[0]

    cursor.execute(
    """
    UPDATE dbo.Claims
    SET claim_status = 'Deleted'
    WHERE policy_id = ?
    """,
    policy_id
    )

    conn.commit()
    affected_rows = cursor.rowcount
    conn.close()

    if affected_rows > 0:
        append_audit_log("SOFT_DELETE", policy_id, old_status, "Deleted")
        print("Claim soft-deleted successfully")
    else:
        print("No claim found")


def restore_claim(policy_id, restore_status="Pending"):

    normalized_status = restore_status.strip().title()
    if normalized_status not in {"Approved", "Pending", "Rejected"}:
        print("Invalid restore status")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    UPDATE dbo.Claims
    SET claim_status = ?
    WHERE policy_id = ?
      AND claim_status = 'Deleted'
    """,
    normalized_status, policy_id
    )

    conn.commit()
    restored_rows = cursor.rowcount
    conn.close()

    if restored_rows > 0:
        append_audit_log("RESTORE", policy_id, "Deleted", normalized_status)
        print("Claim restored successfully")
    else:
        print("No deleted claim found for this policy_id")


def update_claim_amounts(policy_id, claim_amount, recovery_amount):

    if claim_amount < 0 or recovery_amount < 0:
        print("Amounts cannot be negative")
        return

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    UPDATE dbo.Claims
    SET claim_amount = ?, recovery_amount = ?
    WHERE policy_id = ?
    """,
    claim_amount, recovery_amount, policy_id
    )

    conn.commit()
    updated_rows = cursor.rowcount
    conn.close()

    if updated_rows > 0:
        print("Claim amounts updated successfully")
    else:
        print("No claim found")


def get_policy_id_count(policy_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    SELECT COUNT(*)
    FROM dbo.Claims
    WHERE policy_id = ?
    """,
    policy_id
    )

    total = cursor.fetchone()[0]
    conn.close()

    return total


def show_claims_for_policy_id(policy_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    SELECT policy_id, customer_name, policy_type, premium, claim_amount, recovery_amount, claim_status
    FROM dbo.Claims
    WHERE policy_id = ?
    """,
    policy_id
    )

    rows = cursor.fetchall()
    conn.close()

    for row in rows:
        print(row)


def delete_claim_with_details(policy_id, customer_name, claim_status):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    DELETE TOP (1) FROM dbo.Claims
    WHERE policy_id = ?
      AND customer_name = ?
      AND claim_status = ?
    """,
    policy_id, customer_name, claim_status
    )

    conn.commit()
    deleted_rows = cursor.rowcount
    conn.close()

    if deleted_rows > 0:
        print("One matching claim deleted successfully")
    else:
        print("No matching claim found for given details")


def claim_exists(policy_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    SELECT 1
    FROM dbo.Claims
    WHERE policy_id = ?
    """,
    policy_id
    )

    exists = cursor.fetchone() is not None
    conn.close()

    return exists


def search_claims_by_customer_name(customer_name):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    SELECT *
    FROM dbo.Claims
    WHERE customer_name LIKE ?
    """,
    f"%{customer_name}%"
    )

    rows = cursor.fetchall()
    conn.close()

    if rows:
        for row in rows:
            print(row)
    else:
        print("No claims found")


def search_claims_by_policy_type(policy_type):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    SELECT *
    FROM dbo.Claims
    WHERE policy_type = ?
    """,
    policy_type
    )

    rows = cursor.fetchall()
    conn.close()

    if rows:
        for row in rows:
            print(row)
    else:
        print("No claims found")


def bulk_update_claim_status(policy_ids, claim_status):

    normalized_status = claim_status.strip().title()
    if normalized_status not in ALLOWED_STATUSES:
        print("Invalid claim status")
        return

    if not policy_ids:
        print("No policy IDs provided")
        return

    conn = get_connection()
    cursor = conn.cursor()

    placeholders = ",".join(["?" for _ in policy_ids])
    query = f"UPDATE dbo.Claims SET claim_status = ? WHERE policy_id IN ({placeholders})"

    cursor.execute(query, [normalized_status] + policy_ids)
    conn.commit()
    updated_rows = cursor.rowcount
    conn.close()

    for policy_id in policy_ids:
        append_audit_log("BULK_UPDATE_STATUS", policy_id, "", normalized_status)

    print(f"Updated {updated_rows} rows")


def bulk_import_claims_from_csv(file_path):

    required_columns = [
        "policy_id", "customer_name", "policy_type", "premium",
        "claim_amount", "recovery_amount", "claim_status"
    ]

    try:
        df = pd.read_csv(file_path)
    except Exception as error:
        print(f"Unable to read CSV: {error}")
        return

    missing_columns = [column for column in required_columns if column not in df.columns]
    if missing_columns:
        print(f"Missing required columns: {', '.join(missing_columns)}")
        return

    inserted_rows = 0
    skipped_rows = 0

    conn = get_connection()
    cursor = conn.cursor()

    for _, row in df.iterrows():
        policy_id = int(row["policy_id"])
        customer_name = str(row["customer_name"])
        policy_type = str(row["policy_type"])
        premium = float(row["premium"])
        claim_amount = 0.0 if pd.isna(row["claim_amount"]) else float(row["claim_amount"])
        recovery_amount = 0.0 if pd.isna(row["recovery_amount"]) else float(row["recovery_amount"])
        claim_status = str(row["claim_status"]).strip().title()

        is_valid, _ = validate_claim_values(premium, claim_amount, recovery_amount, claim_status)
        if not is_valid:
            skipped_rows += 1
            continue

        cursor.execute(
        """
        SELECT 1
        FROM dbo.Claims
        WHERE policy_id = ?
        """,
        policy_id
        )

        if cursor.fetchone() is not None:
            skipped_rows += 1
            continue

        cursor.execute(
        """
        INSERT INTO dbo.Claims(policy_id, customer_name, policy_type, premium, claim_amount, recovery_amount, claim_status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        policy_id, customer_name, policy_type, premium, claim_amount, recovery_amount, claim_status
        )
        inserted_rows += 1

    conn.commit()
    conn.close()

    print(f"Inserted rows: {inserted_rows}")
    print(f"Skipped rows: {skipped_rows}")


def show_duplicate_policy_ids():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
    """
    SELECT policy_id, COUNT(*) AS duplicate_count
    FROM dbo.Claims
    GROUP BY policy_id
    HAVING COUNT(*) > 1
    ORDER BY policy_id
    """
    )

    rows = cursor.fetchall()
    conn.close()

    if rows:
        for row in rows:
            print(f"policy_id={row[0]}, count={row[1]}")
    else:
        print("No duplicate policy_id found")


def fetch_all_claims_df():

    conn = get_connection()
    df = pd.read_sql("SELECT * FROM dbo.Claims", conn)
    conn.close()
    return df


def fetch_claims_by_status_df(status):

    conn = get_connection()
    df = pd.read_sql(
        "SELECT * FROM dbo.Claims WHERE claim_status = ?",
        conn,
        params=[status]
    )
    conn.close()
    return df


def fetch_claim_by_id_df(policy_id):

    conn = get_connection()
    df = pd.read_sql(
        "SELECT * FROM dbo.Claims WHERE policy_id = ?",
        conn,
        params=[policy_id]
    )
    conn.close()
    return df


def fetch_duplicate_policy_ids_df():

    conn = get_connection()
    df = pd.read_sql(
        """
        SELECT policy_id, COUNT(*) AS duplicate_count
        FROM dbo.Claims
        GROUP BY policy_id
        HAVING COUNT(*) > 1
        ORDER BY policy_id
        """,
        conn
    )
    conn.close()
    return df