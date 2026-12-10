-- ============================================================================
-- 08_data_validation.sql
-- Sales Performance Analytics System - Post-Load Reconciliation & QA Checks
-- ============================================================================

-- 1. Row count check across Staging, Fact, and Dimension tables
SELECT 'STG_SUPERSTORE_CLEANED' AS table_name, COUNT(*) AS row_count FROM STG_SUPERSTORE_CLEANED
UNION ALL
SELECT 'FACT_SALES'             AS table_name, COUNT(*) AS row_count FROM FACT_SALES
UNION ALL
SELECT 'DIM_PRODUCT'            AS table_name, COUNT(*) AS row_count FROM DIM_PRODUCT
UNION ALL
SELECT 'DIM_CUSTOMER'           AS table_name, COUNT(*) AS row_count FROM DIM_CUSTOMER
UNION ALL
SELECT 'DIM_REGION'             AS table_name, COUNT(*) AS row_count FROM DIM_REGION
UNION ALL
SELECT 'DIM_DATE'               AS table_name, COUNT(*) AS row_count FROM DIM_DATE;

-- 2. Reconcile Total Sales, Quantity, and Profit between Staging and Fact
SELECT
    ROUND(SUM(s.sales), 4)    AS stg_total_sales,
    ROUND(SUM(f.sales), 4)    AS fact_total_sales,
    ROUND(SUM(s.sales) - SUM(f.sales), 4) AS sales_diff,
    SUM(s.quantity)           AS stg_total_qty,
    SUM(f.quantity)           AS fact_total_qty,
    ROUND(SUM(s.profit), 4)   AS stg_total_profit,
    ROUND(SUM(f.profit), 4)   AS fact_total_profit
FROM STG_SUPERSTORE_CLEANED s
FULL OUTER JOIN FACT_SALES f ON s.row_id = f.row_id;

-- 3. Check for orphan foreign keys (all counts should be 0)
SELECT
    SUM(CASE WHEN c.customer_id IS NULL THEN 1 ELSE 0 END) AS missing_customers,
    SUM(CASE WHEN p.product_key IS NULL THEN 1 ELSE 0 END) AS missing_products,
    SUM(CASE WHEN r.location_id IS NULL THEN 1 ELSE 0 END) AS missing_regions,
    SUM(CASE WHEN od.date_key IS NULL THEN 1 ELSE 0 END)   AS missing_order_dates,
    SUM(CASE WHEN sd.date_key IS NULL THEN 1 ELSE 0 END)   AS missing_ship_dates
FROM FACT_SALES f
LEFT JOIN DIM_CUSTOMER c ON f.customer_id    = c.customer_id
LEFT JOIN DIM_PRODUCT p  ON f.product_key    = p.product_key
LEFT JOIN DIM_REGION r   ON f.location_id    = r.location_id
LEFT JOIN DIM_DATE od    ON f.order_date_key = od.date_key
LEFT JOIN DIM_DATE sd    ON f.ship_date_key  = sd.date_key;

-- 4. Check for duplicate Row IDs in FACT_SALES (should return 0 rows)
SELECT row_id, COUNT(*) AS occurrences
FROM FACT_SALES
GROUP BY row_id
HAVING COUNT(*) > 1;

-- 5. Verify Power BI summary view totals match FACT_SALES
SELECT
    (SELECT ROUND(SUM(sales), 4) FROM FACT_SALES)             AS fact_sales_total,
    (SELECT ROUND(SUM(sales), 4) FROM VW_POWERBI_SALES_DETAIL) AS view_sales_total;
