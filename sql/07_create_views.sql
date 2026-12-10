-- ============================================================================
-- 07_create_views.sql
-- Sales Performance Analytics System - Views for Power BI Consumption
-- ============================================================================

-- 1. Denormalized Fact-Dimension View for Power BI DirectQuery / Import
CREATE OR REPLACE VIEW VW_POWERBI_SALES_DETAIL AS
SELECT
    f.row_id,
    f.order_id,
    od.full_date                 AS order_date,
    od.year_num                  AS order_year,
    od.quarter_num               AS order_quarter,
    od.month_num                 AS order_month,
    od.month_name                AS order_month_name,
    od.year_month                AS order_year_month,
    sd.full_date                 AS ship_date,
    (sd.full_date - od.full_date) AS shipping_days,
    f.ship_mode,
    c.customer_id,
    c.customer_name,
    c.segment,
    r.country,
    r.region,
    r.state,
    r.city,
    r.postal_code,
    p.product_key,
    p.product_id,
    p.product_name,
    p.category,
    p.sub_category,
    f.sales,
    f.quantity,
    f.discount,
    f.profit
FROM FACT_SALES f
INNER JOIN DIM_DATE od     ON f.order_date_key = od.date_key
INNER JOIN DIM_DATE sd     ON f.ship_date_key  = sd.date_key
INNER JOIN DIM_CUSTOMER c  ON f.customer_id    = c.customer_id
INNER JOIN DIM_REGION r    ON f.location_id    = r.location_id
INNER JOIN DIM_PRODUCT p   ON f.product_key    = p.product_key;

-- 2. Monthly KPI Summary View
CREATE OR REPLACE VIEW VW_MONTHLY_SALES_KPI AS
SELECT
    d.year_num,
    d.month_num,
    d.year_month,
    COUNT(DISTINCT f.order_id)               AS total_orders,
    SUM(f.quantity)                          AS total_quantity,
    ROUND(SUM(f.sales), 4)                   AS total_sales,
    ROUND(SUM(f.profit), 4)                  AS total_profit,
    ROUND(SUM(f.sales) / COUNT(DISTINCT f.order_id), 2) AS avg_order_value,
    ROUND((SUM(f.profit) / SUM(f.sales)) * 100, 2)      AS profit_margin_pct
FROM FACT_SALES f
INNER JOIN DIM_DATE d ON f.order_date_key = d.date_key
GROUP BY d.year_num, d.month_num, d.year_month;

-- 3. Regional & Category Performance View
CREATE OR REPLACE VIEW VW_REGIONAL_CATEGORY_SUMMARY AS
SELECT
    r.region,
    p.category,
    p.sub_category,
    COUNT(DISTINCT f.order_id)               AS total_orders,
    SUM(f.quantity)                          AS total_quantity,
    ROUND(SUM(f.sales), 4)                   AS total_sales,
    ROUND(SUM(f.profit), 4)                  AS total_profit,
    ROUND((SUM(f.profit) / SUM(f.sales)) * 100, 2) AS profit_margin_pct
FROM FACT_SALES f
INNER JOIN DIM_REGION r  ON f.location_id = r.location_id
INNER JOIN DIM_PRODUCT p ON f.product_key = p.product_key
GROUP BY r.region, p.category, p.sub_category;

-- 4. Top Products Performance View
CREATE OR REPLACE VIEW VW_PRODUCT_PERFORMANCE AS
SELECT
    p.product_key,
    p.product_id,
    p.product_name,
    p.category,
    p.sub_category,
    COUNT(DISTINCT f.order_id)               AS order_count,
    SUM(f.quantity)                          AS total_quantity,
    ROUND(SUM(f.sales), 4)                   AS total_sales,
    ROUND(SUM(f.profit), 4)                  AS total_profit,
    ROUND((SUM(f.profit) / SUM(f.sales)) * 100, 2) AS profit_margin_pct
FROM FACT_SALES f
INNER JOIN DIM_PRODUCT p ON f.product_key = p.product_key
GROUP BY p.product_key, p.product_id, p.product_name, p.category, p.sub_category;
