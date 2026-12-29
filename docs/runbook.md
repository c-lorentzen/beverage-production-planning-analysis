# Beverage Production Planning Analysis execution runbook

Run PowerShell commands from the repository root, where [requirements.txt](../requirements.txt) lives. Execute SQL in MySQL Workbench. Stop at the first failed check.

| Goal | Where to start |
| --- | --- |
| Verify the committed data and calculations without MySQL | Sections 1 and 2 |
| Set up a fresh local database | Complete sections 1–3, then run section 4 |
| Repeat the analysis with an existing environment and final schema | Run sections 2 and 4. Skip database setup. |

## 1. Prepare the Python environment

Use Windows PowerShell, a local checkout and Python 3.13. The full pipeline also requires a running MySQL 8 server and a SQL client. The original project used MySQL 8.0.44.

Confirm that `python` resolves to Python 3.13. Create the environment once, then install the pinned dependencies.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Expect `No broken requirements found.` The commands use the virtual environment directly, so activation is optional. Use standard Python execution because several validation checks rely on assertions.

## 2. Run the database-independent tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Expect nine tests and `OK`. The [suite](../tests/test_analysis.py) regenerates plans in memory, compares them with the committed CSV, checks data integrity and tests the statistical functions against small examples and Gold’s reference results. It does not connect to MySQL or overwrite figures.

## 3. Configure MySQL once

### Create the schema

Use an administrative connection. For a **fresh database**, execute these files in order.

1. [01_create_database.sql](../sql/01_create_database.sql) creates `honors_beverage_planning`.
2. [02_create_table.sql](../sql/02_create_table.sql) creates `synthetic_monthly_plans` with the initial `package_size_ml` column.
3. [03_define_case_packaging.sql](../sql/03_define_case_packaging.sql) renames that column to `can_size_ml`, adds `cans_per_case` and updates the constraints.

**Apply migration 03 only once.** It drops an existing constraint and renames a column. Repeating it against a migrated table will fail. If setup was interrupted or the schema already exists, inspect it before executing any migration.

```sql
SHOW CREATE TABLE honors_beverage_planning.synthetic_monthly_plans;
```

Compare the result with the [final schema](../figures/database_erd.svg). Expect eight columns, a unique key on `(plan_month, flavor)`, five checks and packaging defaults of 695 mL and 12 cans. If the final schema is present, skip migrations. If only part of the migration succeeded, resolve the discrepancy before loading data.

### Configure the application account

The [connection module](../src/db_connection.py) connects to `127.0.0.1` on port `3306` as `statistics_isp`. For a new local account, run the following as an administrator. MySQL returns a generated password once. Store it privately. If the account already exists, skip `CREATE USER` and verify its grants.

```sql
CREATE USER 'statistics_isp'@'127.0.0.1' IDENTIFIED BY RANDOM PASSWORD;
GRANT SELECT, INSERT ON honors_beverage_planning.synthetic_monthly_plans
    TO 'statistics_isp'@'127.0.0.1';
SHOW GRANTS FOR 'statistics_isp'@'127.0.0.1';
```

Use the account matching the local connection. If the existing setup uses `'statistics_isp'@'localhost'`, check that account’s grants before creating another account. Enter the password only at the Python prompt. Keep credentials and historical records outside the repository.

Test the connection without loading data.

```powershell
.\.venv\Scripts\python.exe src\db_connection.py
```

Expect `MySQL connection successful!` and a row count of zero for a new table or 112 for a completed load.

## 4. Run or repeat the pipeline

### Generate the synthetic CSV

```powershell
.\.venv\Scripts\python.exe src\generate_synthetic_data.py
```

This overwrites the [synthetic CSV](../data/synthetic/synthetic_monthly_plans.csv). Skip generation to reuse the committed file. The [simulation methodology](synthetic_data_methodology.md) specifies seed 2026 and fictional monthly means. Expect `PASS: All data validation checks passed.` with 112 observations, 16 months and seven flavors.

### Load and verify the plans

```powershell
.\.venv\Scripts\python.exe src\load_synthetic_data.py
```

The loader validates the CSV before connecting. On an empty table it inserts all rows. On subsequent runs it skips insertion and compares the stored row count and seven data fields against the CSV, excluding the generated ID. It commits only after verification and rolls back on error. It never replaces mismatched rows.

Expect `PASS: CSV validation successful.`, `PASS: Database validation successful.` and `Total database records: 112`. To check repeatability, run the same command again. Expect `Table already contains records.` and the same validated count.

### Cross-check descriptive statistics

```powershell
.\.venv\Scripts\python.exe src\descriptive_statistics.py
```

Expect `PASS: Python and SQL statistics match.` followed by seven flavor summaries. Python compares counts, means, minima, maxima, ranges, sample variances and sample standard deviations with unrounded SQL aggregates. Python also calculates medians, quartiles and interquartile ranges.

Optionally execute [04_descriptive_statistics.sql](../sql/04_descriptive_statistics.sql) in Workbench after loading. This read-only report rounds selected results for display and is separate from the automated comparison.

### Run statistical inference

```powershell
.\.venv\Scripts\python.exe src\statistical_inference.py
```

The two-sided one-sample t-test compares Gold’s simulated mean with the fictional baseline of 1,500 cases at α = 0.05.

| Check | Expected result |
| --- | --- |
| Sample size and degrees of freedom | 16 and 15 |
| Mean and sample standard deviation | 1,509.44 and 216.39 cases |
| 95% confidence interval for the mean | 1,394.13 to 1,624.74 cases |
| t-statistic and p-value | 0.1745 and 0.863840 |
| Decision | `Fail to reject H0.` |

### Export the statistical figures

```powershell
.\.venv\Scripts\python.exe src\statistical_visualizations.py
```

Expect `PASS: Statistical visualizations generated.` The script reads MySQL and replaces three 300 DPI PNG files.

- [Planning quantity summary](../figures/planning_quantity_summary.png) ranks means and shows ±1 sample standard deviation. These bars describe spread. The confidence interval for Gold appears in the inference output.
- [Comparative boxplots](../figures/boxplots_by_flavor.png) rank medians and flag Uva’s 859-case observation using median-of-halves quartiles and 1.5 × IQR fences.
- [Histograms](../figures/histograms_by_flavor.png) use five bins per flavor, independent horizontal scales and a common frequency scale.

## 5. Troubleshooting

| Symptom | Action |
| --- | --- |
| Missing interpreter or package | Check the working directory and Python version. Repeat the installation and dependency check in section 1. |
| CSV comparison fails | Check the committed CSV, seed, fictional baselines and pinned NumPy version before regenerating anything. |
| Connection refused or access denied | Check the server, port, matching user and host, password and table grants. Retry the connection test. |
| Unknown packaging column or missing constraint | Inspect `SHOW CREATE TABLE` and compare it with the final schema. Avoid blindly replaying migration 03. |
| Existing rows differ from the CSV | Stop and compare the month–flavor pairs, quantities and packaging. The loader will not repair a partial load. Preserve existing rows during diagnosis. |
| SQL and Python results differ | Verify the 112 stored rows and sample statistics. Compare full-precision results before applying display rounding. |
| Figure export fails | Confirm the database connection and write access to `figures/`. Close any application locking the output files. |
