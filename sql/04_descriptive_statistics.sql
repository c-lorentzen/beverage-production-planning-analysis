-- ==================================================
-- Honors Independent Study Project
-- Descriptive Statistical Analysis
--
-- Purpose:
-- Calculate measures of center and spread for the
-- synthetic monthly production planning quantities.
--
-- Statistical reference:
-- De Veaux, Velleman, and Bock (2020).
-- Stats: Data and Models, 5th Edition.
-- Chapter 2, Sections 2.4 and 2.5.
--
-- All analyzed quantities are synthetic planned cases,
-- not actual company production output.
-- ==================================================

USE honors_beverage_planning;

-- 1. Verify the structure of the synthetic dataset.
-- Confirm the total observations, months, and flavors
-- before performing the statistical calculations.

SELECT
    COUNT(*) AS total_observations,
    COUNT(DISTINCT plan_month) AS total_months,
    COUNT(DISTINCT flavor) AS total_flavors
FROM synthetic_monthly_plans;


-- 2. Calculate descriptive statistics for each flavor.
-- The GROUP BY clause treats each flavor as a
-- separate group of 16 monthly observations.

SELECT
    flavor,

    -- Number of observations in each flavor group.
    COUNT(*) AS sample_size,

    -- Measure of center: arithmetic mean.
    ROUND(AVG(planned_quantity), 2) AS mean_cases,

    -- Minimum and maximum observed quantities.
    MIN(planned_quantity) AS minimum_cases,
    MAX(planned_quantity) AS maximum_cases,

    -- Measure of spread: maximum minus minimum.
    MAX(planned_quantity) -
        MIN(planned_quantity) AS range_cases,

    -- Sample variance using the n - 1 denominator.
    ROUND(
        VAR_SAMP(planned_quantity), 2
    ) AS sample_variance,

    -- Sample standard deviation in cases.
    ROUND(
        STDDEV_SAMP(planned_quantity), 2
    ) AS sample_std_dev

FROM synthetic_monthly_plans

GROUP BY flavor

-- Display flavors from highest to lowest average.
ORDER BY mean_cases DESC;
