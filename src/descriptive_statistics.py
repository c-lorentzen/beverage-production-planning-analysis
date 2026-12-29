
"""
Honors Independent Study Project
Descriptive statistical analysis using Pandas.

Reference: De Veaux et al. (2020),
Stats: Data and Models, 5th ed.,
Chapter 2, Sections 2.4 and 2.5.

All quantities represent synthetic planned cases
"""

import numpy as np
import pandas as pd

from db_connection import get_connection


def retrieve_data():
    """Retrieve observations and SQL summary statistics."""

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # Retrieve individual monthly observations.
            cursor.execute("""
                SELECT plan_month, flavor, planned_quantity
                FROM synthetic_monthly_plans;
            """)

            df = pd.DataFrame(
                cursor.fetchall(),
                columns=cursor.column_names
            )

            # Retrieve SQL statistics for cross-validation.
            cursor.execute("""
                SELECT
                    flavor,
                    COUNT(*) AS sample_size,
                    AVG(planned_quantity) AS mean_cases,
                    MIN(planned_quantity) AS minimum_cases,
                    MAX(planned_quantity) AS maximum_cases,
                    MAX(planned_quantity) -
                        MIN(planned_quantity) AS range_cases,
                    VAR_SAMP(planned_quantity) AS sample_variance,
                    STDDEV_SAMP(planned_quantity) AS sample_std_dev
                FROM synthetic_monthly_plans
                GROUP BY flavor;
            """)

            sql_summary = pd.DataFrame(
                cursor.fetchall(),
                columns=cursor.column_names
            ).set_index("flavor")

    finally:
        connection.close()

    # Convert MySQL DECIMAL values into numeric values.
    df["planned_quantity"] = pd.to_numeric(
        df["planned_quantity"]
    )

    return df, sql_summary


def first_quartile(values):
    """Calculate the median of the lower half."""

    ordered = values.sort_values()
    midpoint = len(ordered) // 2

    return ordered.iloc[:midpoint].median()


def third_quartile(values):
    """Calculate the median of the upper half."""

    ordered = values.sort_values()
    midpoint = (len(ordered) + 1) // 2

    return ordered.iloc[midpoint:].median()


def calculate_statistics(df):
    """Calculate measures of center and spread."""

    # Validate the expected dataset structure.
    assert len(df) == 112
    assert not df.isna().any().any()
    assert df["flavor"].nunique() == 7
    assert (df.groupby("flavor").size() == 16).all()

    return summarize_by_flavor(df)


def summarize_by_flavor(df):
    """Calculate descriptive statistics for each flavor."""

    # Calculate statistics separately for each flavor.
    summary = df.groupby("flavor")["planned_quantity"].agg(
        sample_size="count",
        mean_cases="mean",
        median_cases="median",
        minimum_cases="min",
        maximum_cases="max",
        sample_variance="var",
        sample_std_dev="std",
        q1=first_quartile,
        q3=third_quartile
    )

    # Calculate additional measures of spread.
    summary["range_cases"] = (
        summary["maximum_cases"] - summary["minimum_cases"]
    )

    summary["iqr_cases"] = summary["q3"] - summary["q1"]

    return summary.sort_values(
        "mean_cases", ascending=False
    )


def verify_statistics(summary, sql_summary):
    """Compare Python and SQL statistical calculations."""

    columns = sql_summary.columns.tolist()

    python_values = summary[columns].sort_index()
    sql_values = sql_summary.sort_index()

    # Confirm that both summaries contain the same flavors.
    assert python_values.index.equals(sql_values.index)

    # Allow negligible floating-point differences.
    np.testing.assert_allclose(
        python_values.to_numpy(dtype=float),
        sql_values.to_numpy(dtype=float),
        rtol=1e-9,
        atol=1e-8
    )

    print("PASS: Python and SQL statistics match.")


def main():
    df, sql_summary = retrieve_data()

    summary = calculate_statistics(df)

    verify_statistics(summary, sql_summary)

    # Round only for presentation, not calculations.
    print("\nDescriptive Statistics by Flavor:")
    print(summary.round(2).to_string())


if __name__ == "__main__":
    main()
