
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
from matplotlib.ticker import MaxNLocator

from generate_synthetic_data import RANDOM_SEED, VARIATION_RATE
from descriptive_statistics import (
    retrieve_data,
    calculate_statistics
)


# Define a portable destination for exported figures.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIGURES_DIR = PROJECT_ROOT / "figures"


NAVY = "#122D4A"
BLUE = "#135FB0"
GRAY = "#415971"
PALE = "#EFF6FD"


def add_heading(fig, title, subtitle):
    """Align the title and sampling context across figures."""

    fig.text(0.04, 0.92, title, fontsize=22, weight="bold", color=NAVY)
    fig.text(0.04, 0.86, subtitle, fontsize=13, color=GRAY)


def style_axes(ax, grid_axis="y"):
    """Keep the grid behind the data and simplify the frame."""

    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8, colors=GRAY, labelsize=12)
    ax.set_axisbelow(True)
    ax.grid(axis=grid_axis, color="#DCE5EF")
    ax.xaxis.set_major_formatter("{x:,.0f}")


def save_figure(fig, filename):
    """Export the complete layout at print resolution."""

    fig.savefig(FIGURES_DIR / filename, dpi=300, facecolor="white")
    plt.close(fig)


def create_histograms(df):
    """Share frequency limits while fitting five bins to each flavor."""

    groups = df.groupby("flavor")["planned_quantity"]
    fig, axes = plt.subplots(2, 4, figsize=(15, 8), sharey=True)
    fig.subplots_adjust(left=0.08, right=0.97, bottom=0.13, top=0.77,
                        wspace=0.22, hspace=0.47)
    add_heading(
        fig, "Distribution of monthly planned cases",
        "Five equal-width bins per flavor. Horizontal scales vary by flavor. "
        "All panels share the same frequency scale."
    )

    for ax, (flavor, quantities) in zip(axes.flat, groups):
        style_axes(ax)
        ax.hist(quantities, bins=5, color=BLUE, edgecolor="white", linewidth=1.5)
        ax.set_title(flavor, loc="left", color=NAVY, weight="bold",
                     fontsize=14, pad=10)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))

    fig.supylabel("Frequency (months)", x=0.02, y=0.45, color=NAVY, fontsize=14)
    fig.supxlabel("Monthly planned cases", y=0.03, color=NAVY, fontsize=14)

    # Reserve the eighth panel for the simulation assumptions.
    panel = axes.flat[-1]
    panel.set_facecolor(PALE)
    panel.spines[:].set_visible(False)
    panel.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)
    panel.text(0.07, 0.81, "Simulation design", transform=panel.transAxes,
               fontsize=14, weight="bold", color=NAVY)
    panel.text(
        0.07, 0.70,
        f"{len(df)} synthetic observations\n"
        f"{len(groups)} flavors, {df['plan_month'].nunique()} months each\n"
        f"Fixed seed {RANDOM_SEED}\n"
        f"Assumed SD = {VARIATION_RATE:.0%} of each\nfictional mean",
        transform=panel.transAxes, va="top", linespacing=1.45,
        fontsize=12, color=GRAY
    )
    save_figure(fig, "histograms_by_flavor.png")


def split_outliers(values, q1, q3, iqr):
    """Separate observations outside the 1.5 IQR fences."""

    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr
    inside = values.between(lower_fence, upper_fence)
    return values[inside], values[~inside]


def create_boxplots(df, summary):
    """Compare planning distributions using textbook quartiles."""

    boxplot_stats = []

    for flavor in summary.sort_values("median_cases", ascending=False).index:

        values = df.loc[
            df["flavor"] == flavor,
            "planned_quantity"
        ]

        stats = summary.loc[flavor]

        q1 = stats["q1"]
        q3 = stats["q3"]
        iqr = stats["iqr_cases"]

        inside, outliers = split_outliers(values, q1, q3, iqr)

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

    fig, ax = plt.subplots(figsize=(13, 7))
    fig.subplots_adjust(left=0.11, right=0.97, bottom=0.17, top=0.80)
    add_heading(
        fig, "Monthly planned cases by flavor",
        f"Synthetic plans for {int(summary['sample_size'].iloc[0])} months per flavor"
        "   |   Sorted by median, highest first"
    )
    style_axes(ax)
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_ylabel("Monthly planned cases", fontsize=13, color=NAVY, labelpad=12)

    # Supply the median-of-halves quartiles instead of Matplotlib percentiles.
    ax.bxp(
        boxplot_stats, widths=0.55, patch_artist=True,
        boxprops=dict(facecolor="#CBE2FA", edgecolor=BLUE, linewidth=1.7),
        medianprops=dict(color=NAVY, linewidth=3),
        whiskerprops=dict(color=GRAY, linewidth=1.5),
        capprops=dict(color=GRAY, linewidth=1.5),
        flierprops=dict(marker="o", markerfacecolor=BLUE,
                        markeredgecolor=NAVY, markersize=7)
    )
    for position, box in enumerate(boxplot_stats, start=1):
        for value in box["fliers"]:
            ax.annotate(
                f"{value:,.0f} cases", (position, value),
                xytext=(0, -22), textcoords="offset points",
                ha="center", color=BLUE, fontsize=12, weight="bold",
                bbox=dict(facecolor="white", edgecolor="none", pad=1)
            )

    fig.text(0.04, 0.04, "Boxes show the middle 50% of plans. "
             "Dark lines mark medians. Dots fall beyond the 1.5 \u00d7 IQR fences.",
             fontsize=12, color=GRAY)
    save_figure(fig, "boxplots_by_flavor.png")


def create_planning_summary(summary):
    """Show the sample spread of monthly plans around each flavor mean."""

    ordered = summary.sort_values("mean_cases", ascending=False)
    fig, ax = plt.subplots(figsize=(13, 7))
    fig.subplots_adjust(left=0.19, right=0.78, bottom=0.16, top=0.76)
    add_heading(
        fig, "Average monthly plans and variability",
        f"Synthetic plans for {int(ordered['sample_size'].iloc[0])} months per flavor"
        "   |   Bars show one sample standard deviation on either side of the mean."
    )
    style_axes(ax, grid_axis="x")
    rows = range(len(ordered))
    ax.errorbar(
        ordered["mean_cases"], rows, xerr=ordered["sample_std_dev"],
        fmt="o", color=NAVY, markersize=11, markeredgecolor="white",
        ecolor=BLUE, elinewidth=2.5, capsize=6, capthick=2
    )
    ax.set_yticks(rows, ordered.index)
    ax.set_ylim(len(ordered) - 0.5, -0.5)
    ax.set_xlabel("Monthly planned cases", fontsize=13, color=NAVY, labelpad=10)

    # Keep the values aligned with their rows as the case axis changes.
    ax.text(1.04, 1.02, "Mean \u00b1 SD (cases)", transform=ax.transAxes,
            color=BLUE, weight="bold", fontsize=12)
    for row, stats in enumerate(ordered.itertuples()):
        ax.text(1.04, row, f"{stats.mean_cases:,.1f} \u00b1 {stats.sample_std_dev:,.1f}",
                transform=ax.get_yaxis_transform(), va="center",
                fontsize=12, color=NAVY)

    fig.text(0.04, 0.035, "Standard deviation describes month-to-month spread. "
             "The bars are not confidence intervals.", fontsize=12, color=GRAY)
    save_figure(fig, "planning_quantity_summary.png")


def generate_figures(df):
    """Build all figures from the same validated observations."""

    summary = calculate_statistics(df)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    create_histograms(df)
    create_boxplots(df, summary)
    create_planning_summary(summary)


def main():
    df, _ = retrieve_data()
    generate_figures(df)

    print("PASS: Statistical visualizations generated.")
    print(f"Figures saved to: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
