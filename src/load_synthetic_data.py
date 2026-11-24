
from pathlib import Path

import pandas as pd

from db_connection import get_connection

# Honors Independent Study Project
# Load synthetic planning data into MySQL

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "synthetic"
    / "synthetic_monthly_plans.csv"
)

EXPECTED_RECORDS = 112

COLUMNS = [
    "plan_month",
    "flavor",
    "planned_quantity",
    "quantity_unit",
    "can_size_ml",
    "cans_per_case",
    "production_line_id"
]


def load_data():
    """Read and validate the synthetic CSV dataset."""

    df = pd.read_csv(DATA_FILE)

    assert list(df.columns) == COLUMNS
    assert len(df) == EXPECTED_RECORDS
    assert not df.isna().any().any()
    assert not df.duplicated(
        ["plan_month", "flavor"]
    ).any()

    assert (df["planned_quantity"] > 0).all()
    assert pd.api.types.is_integer_dtype(
        df["planned_quantity"]
    )
    assert (df["quantity_unit"] == "cases").all()
    assert (df["can_size_ml"] == 695).all()
    assert (df["cans_per_case"] == 12).all()
    assert (df["production_line_id"] == 1).all()

    df["plan_month"] = pd.to_datetime(
        df["plan_month"]
    ).dt.date

    print("PASS: CSV validation successful.")

    return df


def insert_data(df):
    """Insert and verify synthetic records in MySQL."""

    records = list(
        df[COLUMNS].itertuples(
            index=False,
            name=None
        )
    )

    insert_query = """
        INSERT INTO synthetic_monthly_plans (
            plan_month,
            flavor,
            planned_quantity,
            quantity_unit,
            can_size_ml,
            cans_per_case,
            production_line_id
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s);
    """

    select_query = """
        SELECT
            plan_month,
            flavor,
            planned_quantity,
            quantity_unit,
            can_size_ml,
            cans_per_case,
            production_line_id
        FROM synthetic_monthly_plans;
    """

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute(select_query)
            existing_records = cursor.fetchall()

            if not existing_records:
                cursor.executemany(
                    insert_query, records
                )
                print("Synthetic records inserted.")
            else:
                print("Table already contains records.")

            # Verify database contents against the CSV.
            cursor.execute(select_query)
            stored_records = cursor.fetchall()

            if (
                len(stored_records) != EXPECTED_RECORDS
                or set(stored_records) != set(records)
            ):
                raise ValueError(
                    "Database records do not match the CSV."
                )

            connection.commit()

            print("PASS: Database validation successful.")
            print(f"Total database records: "
                  f"{len(stored_records)}")

    except Exception:
        connection.rollback()
        print("Transaction rolled back.")
        raise

    finally:
        connection.close()
        print("MySQL connection closed.")


def main():
    df = load_data()
    insert_data(df)


if __name__ == "__main__":
    main()
