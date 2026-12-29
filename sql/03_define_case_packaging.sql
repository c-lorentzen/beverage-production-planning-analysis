-- Beverage Production Planning Analysis
-- Define case packaging and measurement constraints
-- Apply once after 02_create_table.sql

USE honors_beverage_planning;

-- Remove the original packaging constraint.
ALTER TABLE synthetic_monthly_plans
    DROP CHECK chk_package_size;

-- Rename the packaging column and define case size.
ALTER TABLE synthetic_monthly_plans
    RENAME COLUMN package_size_ml TO can_size_ml,
    ADD COLUMN cans_per_case SMALLINT UNSIGNED
        NOT NULL DEFAULT 12;

-- Enforce packaging and measurement rules.
ALTER TABLE synthetic_monthly_plans
    ADD CONSTRAINT chk_can_size
        CHECK (can_size_ml = 695),
    ADD CONSTRAINT chk_cans_per_case
        CHECK (cans_per_case = 12),
    ADD CONSTRAINT chk_quantity_unit
        CHECK (quantity_unit = 'cases');

-- Verify the final table structure.
DESCRIBE synthetic_monthly_plans;

SHOW CREATE TABLE synthetic_monthly_plans;

SELECT COUNT(*) AS total_records
FROM synthetic_monthly_plans;