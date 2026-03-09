import warnings

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SAWarning


def get_engine():

    return create_engine(
        "mssql+pyodbc://@localhost\\SQLEXPRESS/InsuranceDB"
        "?driver=SQL+Server&trusted_connection=yes"
    )

def claims_summary():

    warnings.filterwarnings(
        "ignore",
        message="Unrecognized server version info.*",
        category=SAWarning
    )

    engine = get_engine()

    with engine.connect() as conn:
        df = pd.read_sql(
            "SELECT * FROM dbo.Claims",
            conn
        )

    print(df.head())

    print("\nTotal Claims:",len(df))

    print("\nTotal Amount:",df["claim_amount"].sum())

    return df


def status_wise_counts():

    warnings.filterwarnings(
        "ignore",
        message="Unrecognized server version info.*",
        category=SAWarning
    )

    engine = get_engine()

    query = """
    SELECT claim_status, COUNT(*) AS total_claims
    FROM dbo.Claims
    GROUP BY claim_status
    ORDER BY claim_status
    """

    with engine.connect() as conn:
        df = pd.read_sql(query, conn)

    print(df)

    return df


def top_claims(limit=5):

    warnings.filterwarnings(
        "ignore",
        message="Unrecognized server version info.*",
        category=SAWarning
    )

    engine = get_engine()

    query = f"""
    SELECT TOP ({limit}) *
    FROM dbo.Claims
    ORDER BY claim_amount DESC
    """

    with engine.connect() as conn:
        df = pd.read_sql(query, conn)

    print(df)

    return df


def export_claims_to_csv(file_name="claims_report.csv"):

    warnings.filterwarnings(
        "ignore",
        message="Unrecognized server version info.*",
        category=SAWarning
    )

    engine = get_engine()

    with engine.connect() as conn:
        df = pd.read_sql("SELECT * FROM dbo.Claims", conn)

    df.to_csv(file_name, index=False)
    print(f"Exported to {file_name}")


def flag_claims_less_than_recovery():

    warnings.filterwarnings(
        "ignore",
        message="Unrecognized server version info.*",
        category=SAWarning
    )

    engine = get_engine()

    query = """
    SELECT *
    FROM dbo.Claims
    WHERE claim_amount < recovery_amount
    ORDER BY policy_id
    """

    with engine.connect() as conn:
        df = pd.read_sql(query, conn)

    if df.empty:
        print("No flagged claims found")
    else:
        print("Flagged claims (claim_amount < recovery_amount):")
        print(df)

    return df


def dashboard_metrics():

    warnings.filterwarnings(
        "ignore",
        message="Unrecognized server version info.*",
        category=SAWarning
    )

    engine = get_engine()

    query = """
    SELECT
        COUNT(*) AS total_claims,
        SUM(CASE WHEN claim_status = 'Approved' THEN 1 ELSE 0 END) AS approved_claims,
        SUM(CASE WHEN claim_status = 'Rejected' THEN 1 ELSE 0 END) AS rejected_claims,
        SUM(CASE WHEN claim_status = 'Pending' THEN 1 ELSE 0 END) AS pending_claims,
        AVG(claim_amount) AS avg_claim_amount,
        SUM(claim_amount) AS total_claim_amount
    FROM dbo.Claims
    """

    with engine.connect() as conn:
        df = pd.read_sql(query, conn)

    total_claims = int(df.loc[0, "total_claims"]) if not df.empty else 0
    approved_claims = int(df.loc[0, "approved_claims"]) if not df.empty else 0
    rejected_claims = int(df.loc[0, "rejected_claims"]) if not df.empty else 0
    pending_claims = int(df.loc[0, "pending_claims"]) if not df.empty else 0

    approval_rate = (approved_claims / total_claims * 100) if total_claims else 0
    rejection_rate = (rejected_claims / total_claims * 100) if total_claims else 0
    pending_rate = (pending_claims / total_claims * 100) if total_claims else 0

    print(f"Total Claims: {total_claims}")
    print(f"Approved Claims: {approved_claims} ({approval_rate:.2f}%)")
    print(f"Rejected Claims: {rejected_claims} ({rejection_rate:.2f}%)")
    print(f"Pending Claims: {pending_claims} ({pending_rate:.2f}%)")
    print(f"Average Claim Amount: {df.loc[0, 'avg_claim_amount']}")
    print(f"Total Claim Amount: {df.loc[0, 'total_claim_amount']}")

    return df


def export_dataframe_to_excel(df, file_name="last_operation.xlsx"):

    if df is None or df.empty:
        print("No result to export")
        return

    df.to_excel(file_name, index=False)
    print(f"Exported to {file_name}")