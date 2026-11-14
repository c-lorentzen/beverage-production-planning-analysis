
-- Honors Independent Study Project
-- Synthetic Monthly Production Planning Table

USE honors_beverage_planning;

CREATE TABLE IF NOT EXISTS synthetic_monthly_plans (

    id INT AUTO_INCREMENT PRIMARY KEY,

    plan_month DATE NOT NULL,

    flavor VARCHAR(50) NOT NULL,

    planned_quantity DECIMAL(14,2) NOT NULL,

    quantity_unit VARCHAR(20) NOT NULL,

    package_size_ml SMALLINT UNSIGNED
        NOT NULL DEFAULT 695,

    production_line_id TINYINT UNSIGNED
        NOT NULL DEFAULT 1,

    CONSTRAINT uq_month_flavor
        UNIQUE (plan_month, flavor),

    CONSTRAINT chk_quantity
        CHECK (planned_quantity >= 0),

    CONSTRAINT chk_package_size
        CHECK (package_size_ml = 695),

    CONSTRAINT chk_production_line
        CHECK (production_line_id = 1)

);
