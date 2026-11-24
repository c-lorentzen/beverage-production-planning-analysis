from pathlib import Path

import numpy as np     # Generate random values, calculate standard deviations, round quantities
import pandas as pd    # Generate monthly dates, build tables, sort records, validate data

# Honors Independent Study Project
# Synthetic production planning quantities
# All quantities and parameters are fictional

RANDOM_SEED = 2026
MONTH_COUNT = 16
VARIATION_RATE = 0.15

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Defines the CSV destination
OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "synthetic"
    / "synthetic_monthly_plans.csv"
)

# Fictional monthly baseline quantities (cases)
FLAVOR_BASELINES = {
    "Uva": 1200,
    "Gold": 1500,
    "Ponche de Frutas": 1000,
    "Sandia": 1300,
    "Black": 850,
    "Blue": 1150,
    "Green": 950,
}


def generate_data():
    
    # Random number generator (rng)
    rng = np.random.default_rng(RANDOM_SEED)

    # Generates a sequence of dates in the first day of each month
    months = pd.date_range(
        start="2022-01-01",
        periods=MONTH_COUNT,
        freq="MS"  # "MS" = Month Start
    )

    # empty list for records
    records = []

    for flavor, mean in FLAVOR_BASELINES.items():

        # Calculates the standard deviation
        std_dev = mean * VARIATION_RATE

        # generates random values using a normal distribution
        # X = mean + standard_deviation * Z
        simulated_values = rng.normal(
            loc=mean,
            scale=std_dev,
            size=MONTH_COUNT
        )

        # Convert results into positive, whole-number cases
        quantities = np.maximum(
            1, np.rint(simulated_values)
        ).astype(int)

        # Create individual observations
        for month, quantity in zip(months, quantities):
            records.append({
                "plan_month": month.date(),
                "flavor": flavor,
                "planned_quantity": int(quantity),
                "quantity_unit": "cases",
                "can_size_ml": 695,
                "cans_per_case": 12,
                "production_line_id": 1
            })

    # Dictionaries becomes a table
    df = pd.DataFrame(records)

    # Sorting the dataset
    df = df.sort_values(
        ["plan_month", "flavor"]
    ).reset_index(drop=True)

    return df


def main():
    df = generate_data()

    # Basic data validation
    assert len(df) == 112                       # Exactly 112 observations
    assert df["plan_month"].nunique() == 16     # Exactly 16 unique months
    assert df["flavor"].nunique() == 7          # Exactly 7 unique flavors
    assert not df.isna().any().any()            # No missing values
    assert (df["planned_quantity"] > 0).all()   # Every quantity is positive
    assert pd.api.types.is_integer_dtype(       # Quantities use an integer data type
        df["planned_quantity"]
    )
    assert not df.duplicated(                   # No duplicate month-flavor combinations
        ["plan_month", "flavor"]
    ).any()
    assert (df["cans_per_case"] == 12).all()    # Every case contains 12 cans
    assert (df["can_size_ml"] == 695).all()     # Every can has a nominal size of 695 mL
    assert (df["quantity_unit"] == "cases").all()
    assert (df["production_line_id"] == 1).all()

    # Displaying the output
    print("PASS: All data validation checks passed.")
    print(f"Total observations: {len(df)}")
    print(f"Months: {df['plan_month'].nunique()}")
    print(f"Flavors: {df['flavor'].nunique()}")

    print("\nFirst 10 synthetic observations:")
    print(df.head(10).to_string(index=False))

    # Export the validated synthetic dataset
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(OUTPUT_FILE, index=False)

    print(f"\nDataset successfully exported to:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    main()
