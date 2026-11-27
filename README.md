
# Beverage Production Planning Analysis

## Project Overview

This project analyzes simulated monthly production planning
quantities in a beverage manufacturing process using Python,
MySQL, and statistical methods.

It was developed as an Honors Independent Study Project at
Santa Fe College, combining Industrial Engineering,
Statistics, and Data Analytics.

## Objectives

- Generate a reproducible synthetic dataset.
- Store, retrieve, and validate data using Python and MySQL.
- Analyze production planning quantities using statistical methods.
- Compare planning quantities and variability among seven flavors.
- Apply and interpret inferential statistical methods.

## Technologies

- Python
- NumPy
- Pandas
- Matplotlib
- SciPy
- MySQL
- Git and GitHub

## Dataset

The synthetic dataset contains 112 observations:

- Seven beverage flavors.
- Sixteen months, from January 2022 to April 2023.
- Quantities measured in cases of 12 cans (695 mL each).
- Fictional means and an assumed coefficient of variation of 15%.
- Random seed: 2026.

Historical planning records provided a structural reference.
No confidential historical numerical values are included.

## Project Workflow

1. Generate synthetic data using Python and NumPy.
2. Validate and export the dataset to CSV.
3. Load the synthetic observations into MySQL.
4. Calculate descriptive statistics using SQL and Python.
5. Generate histograms and comparative boxplots.
6. Perform statistical inference using SciPy.
7. Interpret the statistical results.

## Statistical Methods

- Normal distribution simulation
- Mean and median
- Range, variance, and standard deviation
- Quartiles and interquartile range
- Histograms and boxplots
- Outlier identification using the 1.5 × IQR rule
- 95% confidence interval
- Two-tailed one-sample t-test

## Key Findings

- Gold has the highest average planned quantity.
- Black has the lowest average planned quantity.
- Uva has the most consistent planning quantities in
  terms of absolute variability.
- Sandia presents the greatest absolute variability.
- The hypothesis test for Gold found insufficient evidence
  that the simulated mean differs from its fictional baseline.

## Statistical Visualizations

### Histograms

![Histograms](figures/histograms_by_flavor.png)

### Comparative Boxplots

![Boxplots](figures/boxplots_by_flavor.png)

## Reproducing the Project

### 1. Python environment

Create a virtual environment and install the dependencies:

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

### 2. Database configuration

Install and configure MySQL 8.

Execute the following scripts in order for a fresh database:

- sql/01_create_database.sql
- sql/02_create_table.sql
- sql/03_define_case_packaging.sql

Configure a local MySQL user named statistics_isp with
the required database permissions.

The Python connection module prompts for the password
at runtime.

The packaging migration (03) should only be applied once.

### 3. Execute the Python scripts

From the repository root, using the virtual environment:

    .\.venv\Scripts\python.exe src/generate_synthetic_data.py
    .\.venv\Scripts\python.exe src/load_synthetic_data.py
    .\.venv\Scripts\python.exe src/descriptive_statistics.py
    .\.venv\Scripts\python.exe src/statistical_visualizations.py
    .\.venv\Scripts\python.exe src/statistical_inference.py

SQL descriptive statistics can also be calculated using
sql/04_descriptive_statistics.sql.

## Limitations

All quantities are synthetic and represent production
planning rather than actual manufacturing output.

The model excludes downtime, material shortages,
seasonality, and other operational factors.

The statistical findings demonstrate simulated conditions
and do not establish actual company performance.

## Statistical Reference

De Veaux, R. D., Velleman, P. F., & Bock, D. E.
(2020). Stats: Data and Models (5th ed.). Pearson.

## Author

Cristhian Guido Lorentzen Burgos

Honors Independent Study Project — Fall 2026
Santa Fe College
