-- ============================================================================
-- 04_basic_queries.sql
-- Sales Performance Analytics System - Basic Exploration & Filtering Queries
-- ============================================================================

-- 1. Overall KPI Summary
SELECT
    COUNT(*)                         AS total_line_items,
    COUNT(DISTINCT order_id)         AS total_orders,
    SUM(quantity)                    AS total_quantity,
    ROUND(SUM(sales), 2)             AS total_sales,
    ROUND(SUM(profit), 2)            AS total_profit,
    ROUND(SUM(sales) / COUNT(DISTINCT order_id), 2) AS avg_order_value,
    ROUND((SUM(profit) / SUM(sales)) * 100, 2)      AS profit_margin_pct
FROM FACT_SALES;

-- 2. Inspect highest-value individual line items (SELECT, WHERE, ORDER BY)
SELECT
    row_id,
    order_id,
    ship_mode,
    sales,
    quantity,
    discount,
    profit
FROM FACT_SALES
WHERE sales >= 5000
ORDER BY sales DESC;

-- 3. Loss-making discounted transactions
SELECT
    row_id,
    order_id,
    sales,
    quantity,
    discount,
    profit
FROM FACT_SALES
WHERE profit < 0
  AND discount > 0
ORDER BY profit ASC
FETCH FIRST 20 ROWS ONLY;

-- 4. Shipping Mode Breakdown (GROUP BY and HAVING)
SELECT
    ship_mode,
    COUNT(DISTINCT order_id) AS order_count,
    SUM(quantity)            AS total_units,
    ROUND(SUM(sales), 2)     AS total_sales,
    ROUND(SUM(profit), 2)    AS total_profit
FROM FACT_SALES
GROUP BY ship_mode
HAVING SUM(sales) > 100000
ORDER BY total_sales DESC;

-- 5. Product count by Category and Sub-Category
SELECT
    category,
    sub_category,
    COUNT(*) AS distinct_products
FROM DIM_PRODUCT
GROUP BY category, sub_category
ORDER BY category, distinct_products DESC;
