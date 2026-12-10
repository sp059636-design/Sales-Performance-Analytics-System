-- ============================================================================
-- 05_joins_and_aggregations.sql
-- Sales Performance Analytics System - Star Schema Joins & Business Aggregations
-- ============================================================================

-- 1. Regional Sales & Profitability Performance (INNER JOIN)
SELECT
    r.region,
    COUNT(DISTINCT f.order_id)               AS total_orders,
    SUM(f.quantity)                          AS total_quantity,
    ROUND(SUM(f.sales), 2)                   AS total_sales,
    ROUND(SUM(f.profit), 2)                  AS total_profit,
    ROUND((SUM(f.profit) / SUM(f.sales)) * 100, 2) AS profit_margin_pct
FROM FACT_SALES f
INNER JOIN DIM_REGION r ON f.location_id = r.location_id
GROUP BY r.region
ORDER BY total_sales DESC;

-- 2. Category & Sub-Category Performance
SELECT
    p.category,
    p.sub_category,
    COUNT(*)                                 AS line_items,
    SUM(f.quantity)                          AS total_quantity,
    ROUND(SUM(f.sales), 2)                   AS total_sales,
    ROUND(SUM(f.profit), 2)                  AS total_profit,
    ROUND(AVG(f.discount) * 100, 2)          AS avg_discount_pct
FROM FACT_SALES f
INNER JOIN DIM_PRODUCT p ON f.product_key = p.product_key
GROUP BY p.category, p.sub_category
HAVING SUM(f.sales) > 10000
ORDER BY p.category, total_sales DESC;

-- 3. Customer Segment Analysis
SELECT
    c.segment,
    COUNT(DISTINCT c.customer_id)            AS active_customers,
    COUNT(DISTINCT f.order_id)               AS total_orders,
    ROUND(SUM(f.sales), 2)                   AS total_sales,
    ROUND(SUM(f.profit), 2)                  AS total_profit,
    ROUND(SUM(f.sales) / COUNT(DISTINCT f.order_id), 2) AS avg_order_value
FROM FACT_SALES f
INNER JOIN DIM_CUSTOMER c ON f.customer_id = c.customer_id
GROUP BY c.segment
ORDER BY total_sales DESC;

-- 4. Top 10 Products by Total Sales
SELECT
    p.product_key,
    p.product_id,
    p.product_name,
    p.category,
    p.sub_category,
    SUM(f.quantity)       AS total_units_sold,
    ROUND(SUM(f.sales), 2)  AS total_sales,
    ROUND(SUM(f.profit), 2) AS total_profit
FROM FACT_SALES f
INNER JOIN DIM_PRODUCT p ON f.product_key = p.product_key
GROUP BY p.product_key, p.product_id, p.product_name, p.category, p.sub_category
ORDER BY total_sales DESC
FETCH FIRST 10 ROWS ONLY;

-- 5. Top 10 Customers by Sales & Order Frequency (LEFT JOIN check)
SELECT
    c.customer_id,
    c.customer_name,
    c.segment,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.quantity)            AS total_items,
    ROUND(SUM(f.sales), 2)     AS total_sales,
    ROUND(SUM(f.profit), 2)    AS total_profit
FROM DIM_CUSTOMER c
LEFT JOIN FACT_SALES f ON c.customer_id = f.customer_id
GROUP BY c.customer_id, c.customer_name, c.segment
HAVING COUNT(f.row_id) > 0
ORDER BY total_sales DESC
FETCH FIRST 10 ROWS ONLY;

-- 6. Top 10 States by Sales
SELECT
    r.state,
    r.region,
    COUNT(DISTINCT f.order_id) AS total_orders,
    ROUND(SUM(f.sales), 2)     AS total_sales,
    ROUND(SUM(f.profit), 2)    AS total_profit
FROM FACT_SALES f
INNER JOIN DIM_REGION r ON f.location_id = r.location_id
GROUP BY r.state, r.region
ORDER BY total_sales DESC
FETCH FIRST 10 ROWS ONLY;
