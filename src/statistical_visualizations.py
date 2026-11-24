
"""
Honors Independent Study Project
Statistical visualizations of synthetic planning data.

Reference: De Veaux et al. (2020),
Stats: Data and Models, 5th ed.
Chapter 2, Section 2.2.
Chapter 4, Section 4.1.
"""

from pathlib import Path

import matplotlib.pyplot as plt

from descriptive_statistics import (
    retrieve_data,
    calculate_statistics
)


# Define a portable destination for exported figures.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIGURES_DIR = PROJECT_ROOT / "figures"


def create_histograms(df):
    """Display the quantity distribution of each flavor."""

    flavors = sorted(df["flavor"].unique())

    # Organize seven histograms in a single figure.
    fig, axes = plt.subplots(
        2, 4, figsize=(16, 8)
    )

    for ax, flavor in zip(axes.flat, flavors):

        quantities = df.loc[
            df["flavor"] == flavor,
            "planned_quantity"
        ]

        # Group the 16 observations into five bins.
        ax.hist(
            quantities,
            bins=5,
            edgecolor="black"
        )

        ax.set_title(flavor)
        ax.set_xlabel("Planned cases")
        ax.set_ylabel("Frequency")

    # Hide the unused eighth subplot.
    axes.flat[-1].set_visible(False)

    fig.suptitle(
        "Distribution of Synthetic Monthly Planning Quantities"
    )

    fig.tight_layout()

    fig.savefig(
        FIGURES_DIR / "histograms_by_flavor.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)


def create_boxplots(df, summary):
    """Compare planning distributions using textbook quartiles."""

    boxplot_stats = []

    for flavor in sorted(summary.index):

        values = df.loc[
            df["flavor"] == flavor,
            "planned_quantity"
        ]

        stats = summary.loc[flavor]

        q1 = stats["q1"]
        q3 = stats["q3"]
        iqr = stats["iqr_cases"]

        # Calculate the textbook's outlier fences.
        lower_fence = q1 - 1.5 * iqr
        upper_fence = q3 + 1.5 * iqr

        # Identify observations inside and outside the fences.
        inside = values[
            values.between(lower_fence, upper_fence)
        ]

        outliers = values[
            ~values.between(lower_fence, upper_fence)
        ]

        # Use previously calculated textbook quartiles.
        boxplot_stats.append({
            "label": flavor,
            "med": stats["median_cases"],
            "q1": q1,
            "q3": q3,
            "whislo": inside.min(),
            "whishi": inside.max(),
            "fliers": outliers.tolist()
        })

    fig, ax = plt.subplots(figsize=(12, 6))

    # Draw boxplots using our calculated statistics.
    ax.bxp(
        boxplot_stats,
        showfliers=True,
        patch_artist=True
    )

    ax.set_title(
        "Comparison of Synthetic Planning Quantities by Flavor"
    )

    ax.set_xlabel("Four Loko flavor")
    ax.set_ylabel("Monthly planned cases")
    ax.tick_params(axis="x", labelrotation=20)
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()

    fig.savefig(
        FIGURES_DIR / "boxplots_by_flavor.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)


def main():
    # Reuse the existing database and statistics functions.
    df, _ = retrieve_data()
    summary = calculate_statistics(df)

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    create_histograms(df)
    create_boxplots(df, summary)

    print("PASS: Statistical visualizations generated.")
    print(f"Figures saved to: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
