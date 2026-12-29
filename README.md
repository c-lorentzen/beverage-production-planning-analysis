# Beverage Production Planning Analysis

## Project overview

Which beverage flavors have the largest monthly plans, and which vary most from month to month? This industrial engineering project uses Python and MySQL to compare planned case volumes across **seven flavors over 16 months**.

A production planning internship at Industrias LURI inspired the question and the month-by-flavor structure. All 112 observations and the parameters used to generate them are fictional. Historical company quantities remain private.

## Key technical accomplishments

- Built a deterministic NumPy simulation and validated its output against the committed CSV.
- Designed a constrained MySQL schema and an idempotent loader that verifies records before committing and rolls back on error.
- Cross-validated descriptive statistics in SQL and Python, then used SciPy to estimate a confidence interval and test a fictional planning baseline.
- Implemented nine database-independent unit and regression tests and manually validated the end-to-end MySQL workflow.

## Technology stack

Python 3.13, NumPy, pandas, SciPy, Matplotlib, MySQL 8, MySQL Connector/Python and `unittest`. The [dependency list](requirements.txt) pins package versions.

## Data pipeline architecture

![Synthetic plans flow from NumPy through CSV validation and MySQL to descriptive analysis, inference and visualization. Tests run separately.](figures/data_pipeline.svg)

## Dataset and simulation methodology

The [synthetic dataset](data/synthetic/synthetic_monthly_plans.csv) contains one plan per flavor per month from January 2022 through April 2023. Each case contains 12 cans of 695 mL.

With seed `2026`, NumPy draws independent monthly quantities from a normal distribution for each flavor. The assumed standard deviation is 15% of that flavor’s fictional mean. The generator rounds to whole cases and enforces a minimum of one. See the [simulation assumptions and baselines](docs/synthetic_data_methodology.md).

## Database design

The single table uses a primary key and a unique month–flavor pair to prevent duplicate plans. MySQL checks for nonnegative quantities, case units, fixed packaging and production line 1. Python additionally requires positive whole cases.

![Final synthetic_monthly_plans table with eight columns, keys, defaults and five check constraints](figures/database_erd.svg)

## Statistical analysis and key findings

| Flavor | Finding in the simulated sample |
| --- | --- |
| Gold | Highest monthly mean at **1,509.44 cases** |
| Sandia | Greatest absolute variability, with a sample standard deviation of **263.07 cases** |
| Uva | Smallest sample standard deviation at **133.21 cases**, with one low outlier of **859 cases** |

**Gold’s fictional baseline was 1,500 cases.** The 95% confidence interval for the mean was **1,394.13 to 1,624.74 cases**. A two-sided one-sample t-test gave *t*(15) = 0.1745 and *p* = 0.863840. At α = 0.05, the sample provided insufficient evidence to reject the null hypothesis that the mean equals 1,500 cases.

## Statistical visualizations

### Planned volume and variability

Points show sample means. Bars extend one sample standard deviation in each direction and describe monthly spread.

![Mean planned cases and sample standard deviations by flavor, ranked by mean](figures/planning_quantity_summary.png)

### Comparative boxplots

The analysis uses the median of each half of the ordered sample for its quartiles. Values beyond the 1.5 × IQR fences are flagged as potential outliers.

![Boxplots ranked by median with Uva’s 859-case observation labeled](figures/boxplots_by_flavor.png)

The [five-bin histograms](figures/histograms_by_flavor.png) share a frequency scale and use separate case ranges for each flavor.

## Automated testing and validation

The [nine tests](tests/test_analysis.py) check reproducibility, dataset integrity, descriptive statistics, quartiles, outlier detection, inference and the Gold regression results. They require no running database.

The separate manual integration check covers loading and verifying 112 MySQL rows, comparing SQL and pandas results, running inference and exporting all three charts.

## Repository structure

| Directory | Contents |
| --- | --- |
| [src](src/) | Simulation, database access, ingestion, analysis and plotting |
| [sql](sql/) | Database setup, schema migration and descriptive queries |
| [data/synthetic](data/synthetic/) | Reproducible monthly plans |
| [figures](figures/) | Architecture, schema and statistical figures |
| [tests](tests/) | Unit and regression tests |
| [docs](docs/) | Execution guide and simulation methodology |

## Quick start

To run the tests without a MySQL server, run these commands from the repository root in PowerShell with Python 3.13.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

For the full workflow, follow the [execution runbook](docs/runbook.md).

## Limitations

The simulation omits trend, seasonality, downtime and material shortages. Its short, independent samples cannot establish actual manufacturing output, forecast demand or measure operational performance.

## Academic context and authorship

**Cristhian Guido Lorentzen Burgos** developed this project as a Fall 2026 Honors Independent Study at Santa Fe College.

Statistical reference — De Veaux, R. D., Velleman, P. F., & Bock, D. E. (2020). *Stats: Data and Models* (5th ed.). Pearson.
