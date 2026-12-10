-- ============================================================================
-- 02_constraints.sql
-- Sales Performance Analytics System - Keys, Constraints, and Indexes
-- ============================================================================

-- --- Primary Keys ---
ALTER TABLE DIM_PRODUCT
    ADD CONSTRAINT pk_dim_product PRIMARY KEY (product_key);

ALTER TABLE DIM_CUSTOMER
    ADD CONSTRAINT pk_dim_customer PRIMARY KEY (customer_id);

ALTER TABLE DIM_REGION
    ADD CONSTRAINT pk_dim_region PRIMARY KEY (location_id);

ALTER TABLE DIM_DATE
    ADD CONSTRAINT pk_dim_date PRIMARY KEY (date_key);

ALTER TABLE FACT_SALES
    ADD CONSTRAINT pk_fact_sales PRIMARY KEY (row_id);

-- --- Unique Constraints ---
ALTER TABLE DIM_DATE
    ADD CONSTRAINT uq_dim_date_full_date UNIQUE (full_date);

-- Ensure unique geographic combinations even when postal_code is NULL (e.g., Burlington, VT)
CREATE UNIQUE INDEX uq_dim_region_geo
    ON DIM_REGION (country, region, state, city, NVL(postal_code, 'MISSING'));

-- --- Foreign Keys on FACT_SALES ---
ALTER TABLE FACT_SALES
    ADD CONSTRAINT fk_fact_order_date
    FOREIGN KEY (order_date_key) REFERENCES DIM_DATE (date_key);

ALTER TABLE FACT_SALES
    ADD CONSTRAINT fk_fact_ship_date
    FOREIGN KEY (ship_date_key) REFERENCES DIM_DATE (date_key);

ALTER TABLE FACT_SALES
    ADD CONSTRAINT fk_fact_customer
    FOREIGN KEY (customer_id) REFERENCES DIM_CUSTOMER (customer_id);

ALTER TABLE FACT_SALES
    ADD CONSTRAINT fk_fact_region
    FOREIGN KEY (location_id) REFERENCES DIM_REGION (location_id);

ALTER TABLE FACT_SALES
    ADD CONSTRAINT fk_fact_product
    FOREIGN KEY (product_key) REFERENCES DIM_PRODUCT (product_key);

-- --- Business Check Constraints ---
-- Note: Profit is intentionally unconstrained because negative/zero profits are valid losses.
ALTER TABLE FACT_SALES
    ADD CONSTRAINT chk_fact_sales_positive CHECK (sales > 0);

ALTER TABLE FACT_SALES
    ADD CONSTRAINT chk_fact_quantity_positive CHECK (quantity > 0);

ALTER TABLE FACT_SALES
    ADD CONSTRAINT chk_fact_discount_range CHECK (discount >= 0 AND discount <= 1);

ALTER TABLE FACT_SALES
    ADD CONSTRAINT chk_fact_ship_after_order CHECK (ship_date_key >= order_date_key);

ALTER TABLE DIM_REGION
    ADD CONSTRAINT chk_dim_region_name CHECK (region IN ('West', 'East', 'Central', 'South'));

ALTER TABLE DIM_CUSTOMER
    ADD CONSTRAINT chk_dim_customer_segment CHECK (segment IN ('Consumer', 'Corporate', 'Home Office'));

-- --- Performance Indexes for Joins & Analytical Queries ---
CREATE INDEX idx_fact_order_id        ON FACT_SALES (order_id);
CREATE INDEX idx_fact_order_date_key  ON FACT_SALES (order_date_key);
CREATE INDEX idx_fact_ship_date_key   ON FACT_SALES (ship_date_key);
CREATE INDEX idx_fact_customer_id     ON FACT_SALES (customer_id);
CREATE INDEX idx_fact_location_id     ON FACT_SALES (location_id);
CREATE INDEX idx_fact_product_key     ON FACT_SALES (product_key);
CREATE INDEX idx_dim_product_category ON DIM_PRODUCT (category, sub_category);
CREATE INDEX idx_dim_region_region    ON DIM_REGION (region, state);
CREATE INDEX idx_dim_date_year_month  ON DIM_DATE (year_month);
