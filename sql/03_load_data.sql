-- ============================================================================
-- 03_load_data.sql
-- Sales Performance Analytics System - Load Star Schema from Staging Table
-- ============================================================================
-- Prerequisites:
--   1. Run 01_create_tables.sql and 02_constraints.sql.
--   2. Load data/processed/superstore_cleaned.csv into STG_SUPERSTORE_CLEANED
--      using SQL*Loader, Oracle SQL Developer Import, or `python -m src.load_to_oracle`.
--   3. Execute this script to populate Dimension and Fact tables cleanly.
-- ============================================================================

-- 1. Populate DIM_PRODUCT (1,894 unique Product Keys)
INSERT INTO DIM_PRODUCT (product_key, product_id, product_name, category, sub_category)
SELECT DISTINCT
    s.product_key,
    s.product_id,
    s.product_name,
    s.category,
    s.sub_category
FROM STG_SUPERSTORE_CLEANED s
WHERE NOT EXISTS (
    SELECT 1
    FROM DIM_PRODUCT p
    WHERE p.product_key = s.product_key
);

-- 2. Populate DIM_CUSTOMER (793 unique customers)
INSERT INTO DIM_CUSTOMER (customer_id, customer_name, segment)
SELECT DISTINCT
    s.customer_id,
    s.customer_name,
    s.segment
FROM STG_SUPERSTORE_CLEANED s
WHERE NOT EXISTS (
    SELECT 1
    FROM DIM_CUSTOMER c
    WHERE c.customer_id = s.customer_id
);

-- 3. Populate DIM_REGION (632 unique geography combinations)
INSERT INTO DIM_REGION (country, region, state, city, postal_code)
SELECT DISTINCT
    s.country,
    s.region,
    s.state,
    s.city,
    s.postal_code
FROM STG_SUPERSTORE_CLEANED s
WHERE NOT EXISTS (
    SELECT 1
    FROM DIM_REGION r
    WHERE r.country = s.country
      AND r.region = s.region
      AND r.state = s.state
      AND r.city = s.city
      AND NVL(r.postal_code, 'MISSING') = NVL(s.postal_code, 'MISSING')
);

-- 4. Populate DIM_DATE from all distinct Order Date and Ship Date values
INSERT INTO DIM_DATE (
    date_key,
    full_date,
    year_num,
    quarter_num,
    month_num,
    month_name,
    year_month,
    day_of_month,
    day_of_week,
    day_name
)
SELECT
    TO_NUMBER(TO_CHAR(d.dt, 'YYYYMMDD'))                AS date_key,
    d.dt                                                AS full_date,
    TO_NUMBER(TO_CHAR(d.dt, 'YYYY'))                    AS year_num,
    TO_NUMBER(TO_CHAR(d.dt, 'Q'))                       AS quarter_num,
    TO_NUMBER(TO_CHAR(d.dt, 'MM'))                      AS month_num,
    RTRIM(TO_CHAR(d.dt, 'Month', 'NLS_DATE_LANGUAGE=ENGLISH')) AS month_name,
    TO_CHAR(d.dt, 'YYYY-MM')                            AS year_month,
    TO_NUMBER(TO_CHAR(d.dt, 'DD'))                      AS day_of_month,
    TO_NUMBER(TO_CHAR(d.dt, 'D'))                       AS day_of_week,
    RTRIM(TO_CHAR(d.dt, 'Day', 'NLS_DATE_LANGUAGE=ENGLISH')) AS day_name
FROM (
    SELECT DISTINCT order_date AS dt FROM STG_SUPERSTORE_CLEANED
    UNION
    SELECT DISTINCT ship_date  AS dt FROM STG_SUPERSTORE_CLEANED
) d
WHERE NOT EXISTS (
    SELECT 1
    FROM DIM_DATE dd
    WHERE dd.date_key = TO_NUMBER(TO_CHAR(d.dt, 'YYYYMMDD'))
);

-- 5. Populate FACT_SALES (9,993 sales line items)
INSERT INTO FACT_SALES (
    row_id,
    order_id,
    order_date_key,
    ship_date_key,
    customer_id,
    location_id,
    product_key,
    ship_mode,
    sales,
    quantity,
    discount,
    profit
)
SELECT
    s.row_id,
    s.order_id,
    TO_NUMBER(TO_CHAR(s.order_date, 'YYYYMMDD')) AS order_date_key,
    TO_NUMBER(TO_CHAR(s.ship_date, 'YYYYMMDD'))  AS ship_date_key,
    s.customer_id,
    r.location_id,
    s.product_key,
    s.ship_mode,
    s.sales,
    s.quantity,
    s.discount,
    s.profit
FROM STG_SUPERSTORE_CLEANED s
INNER JOIN DIM_REGION r
    ON r.country = s.country
   AND r.region = s.region
   AND r.state = s.state
   AND r.city = s.city
   AND NVL(r.postal_code, 'MISSING') = NVL(s.postal_code, 'MISSING')
WHERE NOT EXISTS (
    SELECT 1
    FROM FACT_SALES f
    WHERE f.row_id = s.row_id
);

COMMIT;
