import pyodbc

def get_connection():

    conn = pyodbc.connect(
        "DRIVER={SQL Server};"
        "SERVER=localhost\\SQLEXPRESS;"
        "DATABASE=InsuranceDB;"
        "Trusted_Connection=yes;"
    )

    return conn


def check_dependencies():
    import pandas as pd
    import sqlalchemy

    print("pyodbc OK")
    print(f"sqlalchemy OK ({sqlalchemy.__version__})")
    print(f"pandas OK ({pd.__version__})")


if __name__ == "__main__":
    check_dependencies()