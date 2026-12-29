
"""
Honors Independent Study Project
Confidence interval and hypothesis test for Gold.

Reference: De Veaux et al. (2020),
Stats: Data and Models, 5th ed.
Chapter 17, p. 513.
Chapter 18, pp. 549-550.
"""

import numpy as np
from scipy.stats import t

from descriptive_statistics import retrieve_data


# Fictional baseline and significance level.
FLAVOR = "Gold"
HYPOTHESIZED_MEAN = 1500
ALPHA = 0.05


def analyze_mean(values):
    """Calculate a t-interval and one-sample t-test."""

    # Calculate sample statistics.
    n = len(values)
    mean = values.mean()
    std_dev = values.std(ddof=1)
    df = n - 1

    # Estimate the standard error of the sample mean.
    standard_error = std_dev / np.sqrt(n)

    # Chapter 17: 95% confidence interval.
    t_critical = t.ppf(1 - ALPHA / 2, df)
    margin_error = t_critical * standard_error

    lower_bound = mean - margin_error
    upper_bound = mean + margin_error

    # Chapter 18: two-tailed one-sample t-test.
    t_statistic = (
        mean - HYPOTHESIZED_MEAN
    ) / standard_error

    # Calculate the probability in both tails.
    p_value = 2 * t.sf(abs(t_statistic), df)

    # Display sample statistics and inference results.
    print(f"\nStatistical Inference: {FLAVOR}")
    print(f"Sample size: {n}")
    print(f"Sample mean: {mean:.2f} cases")
    print(f"Sample standard deviation: {std_dev:.2f}")
    print(f"Degrees of freedom: {df}")
    print(f"Standard error: {standard_error:.2f}")

    print("\n95% Confidence Interval:")
    print(f"Critical t-value: {t_critical:.4f}")
    print(f"Margin of error: {margin_error:.2f}")
    print(f"Interval: ({lower_bound:.2f}, "
          f"{upper_bound:.2f}) cases")

    print("\nOne-Sample t-Test:")
    print(f"Hypothesized mean: {HYPOTHESIZED_MEAN}")
    print(f"t-statistic: {t_statistic:.4f}")
    print(f"P-value: {p_value:.6f}")

    # Apply the hypothesis test decision rule.
    reject_null = p_value <= ALPHA
    if reject_null:
        print("Decision: Reject H0.")
    else:
        print("Decision: Fail to reject H0.")

    return {
        "sample_size": n,
        "mean": mean,
        "std_dev": std_dev,
        "interval": (lower_bound, upper_bound),
        "t_statistic": t_statistic,
        "p_value": p_value,
        "reject_null": reject_null,
    }


def main():
    # Retrieve synthetic observations from MySQL.
    df, _ = retrieve_data()

    # Select the flavor with the highest fictional baseline.
    values = df.loc[
        df["flavor"] == FLAVOR,
        "planned_quantity"
    ]

    # Verify the expected sample before analysis.
    assert len(values) == 16
    assert not values.isna().any()
    assert values.std(ddof=1) > 0

    analyze_mean(values)


if __name__ == "__main__":
    main()
