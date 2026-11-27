# Project Execution Runbook

Beverage Production Planning Analysis — Honors Independent Study Project

This guide explains how to run the project, what each script does, and how to check the results. All analyzed quantities are synthetic production planning quantities, not actual production output.

## 1. First-time setup (Windows PowerShell)

Open PowerShell in the repository root (the folder containing `README.md`). Use Python 3.13, Git, and MySQL 8. The original project used MySQL 8.0.44.

Create the virtual environment and install dependencies if they are not already configured:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

For a fresh MySQL installation, start the MySQL server and use an administrative connection in MySQL Workbench to execute these scripts in order:

1. `sql/01_create_database.sql` — creates the database.
2. `sql/02_create_table.sql` — creates the initial table.
3. `sql/03_define_case_packaging.sql` — adds the final packaging fields and constraints. Apply this migration only once to a newly created initial table.

The Python connection module uses `127.0.0.1`, port `3306`, database `honors_beverage_planning`, and user `statistics_isp`. Create the local account if necessary and grant it access to this database. For example, using an administrator connection, substitute your own password before executing:

```sql
CREATE USER IF NOT EXISTS 'statistics_isp'@'localhost'
    IDENTIFIED BY 'REPLACE_WITH_YOUR_OWN_PASSWORD';
GRANT SELECT, INSERT ON honors_beverage_planning.*
    TO 'statistics_isp'@'localhost';
```

If the account already exists, use its existing password or have the administrator configure it. Never save your real password in the repository. The Python scripts prompt for it when connecting to MySQL.

Do not repeat the database migration if your database is already configured.

## 2. Routine execution

Run the following commands from the repository root, one at a time. Check that each step succeeds before continuing. Enter your local MySQL password when prompted.

### Step 1 — Generate synthetic data

```powershell
.\.venv\Scripts\python.exe src\generate_synthetic_data.py
```

- Reads the fictional means defined in the script, not the original company records.
- Uses NumPy, a Normal model, a 15% assumed coefficient of variation, and seed 2026.
- Validates and exports 112 observations (seven flavors across 16 months).
- Output: `data/synthetic/synthetic_monthly_plans.csv`.

### Step 2 — Load data into MySQL

```powershell
.\.venv\Scripts\python.exe src\load_synthetic_data.py
```

- Reads and validates the synthetic CSV using Pandas.
- Uses the shared `db_connection.py` module to connect to MySQL.
- Inserts records into `synthetic_monthly_plans` if the table is empty; otherwise it verifies existing records against the CSV.
- Expected result: 112 matching database records, no duplicate insertion. If the records differ, investigate before proceeding.

### Step 3 — Calculate descriptive statistics

```powershell
.\.venv\Scripts\python.exe src\descriptive_statistics.py
```

- Retrieves monthly planning quantities and SQL summaries from MySQL.
- Calculates sample size, mean, median, minimum, maximum, range, sample variance, sample standard deviation, quartiles, and IQR for each flavor.
- Cross-checks the statistics shared by Python and SQL before displaying them.
- Expected result: `PASS: Python and SQL statistics match.` followed by a seven-flavor summary in the terminal.

Optional: run `sql/04_descriptive_statistics.sql` in MySQL Workbench to display the SQL descriptive statistics separately.

### Step 4 — Generate statistical visualizations

```powershell
.\.venv\Scripts\python.exe src\statistical_visualizations.py
```

- Reuses data retrieval and descriptive statistics functions.
- Creates histograms and comparative boxplots, including potential outliers based on the 1.5 × IQR rule.
- Expected result: `PASS: Statistical visualizations generated.`
- Output files: `figures/histograms_by_flavor.png` and `figures/boxplots_by_flavor.png`.

### Step 5 — Perform statistical inference

```powershell
.\.venv\Scripts\python.exe src\statistical_inference.py
```

- Retrieves Gold's 16 synthetic observations.
- Uses SciPy and NumPy to calculate a 95% t-confidence interval and a two-tailed one-sample t-test against the fictional baseline of 1,500 cases.
- Output: statistical inference results in the terminal.

Expected results for the original dataset:

| Measure | Result |
| --- | ---: |
| Sample size | 16 |
| Sample mean (cases) | 1509.44 |
| Sample standard deviation (cases) | 216.39 |
| Degrees of freedom | 15 |
| 95% confidence interval (cases) | (1394.13, 1624.74) |
| P-value | 0.863840 |
| Decision | Fail to reject H0 |

The inference demonstrates sampling variability under simulated conditions; it is not evidence about actual company operations.

## 3. How the components connect

```text
Fictional parameters + structural reference (no historical values)
    -> Python data generation
    -> Synthetic CSV
    -> Python validation and loading
    -> MySQL database
    -> SQL and Python descriptive statistics
    -> Histograms, boxplots and statistical inference
    -> Results and interpretation
```

`db_connection.py` is a shared database connection module imported by other scripts. It does not need to be executed separately during the routine pipeline.

## 4. Troubleshooting

| Problem | What to check |
| --- | --- |
| Python executable not found | Open PowerShell in the repository root and confirm `.venv` exists. |
| Missing Python library | Install dependencies using `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`. |
| MySQL connection error | Confirm the MySQL server is running and the account, password and database are correct. |
| Table missing | Complete the first-time database setup. |
| Existing database records differ from CSV | Verify the generation parameters, CSV and database records; do not delete records automatically. |
| Python and SQL statistics differ | Stop and inspect the dataset and statistical calculations. |

The fixed seed, unchanged model parameters, and pinned dependency versions support reproducibility. Keep confidential records and credentials outside the repository.
