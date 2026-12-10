-- ============================================================================
-- 06_advanced_analytics.sql
-- Sales Performance Analytics System - Window Functions, CTEs & Trends
-- ============================================================================

-- 1. Monthly Sales Trend with LAG (Previous Month) & Running Total (CTE + Window)
WITH monthly_sales AS (
    SELECT
        d.year_num,
        d.month_num,
        d.year_month,
        COUNT(DISTINCT f.order_id) AS total_orders,
        ROUND(SUM(f.sales), 2)     AS monthly_sales,
        ROUND(SUM(f.profit), 2)    AS monthly_profit
    FROM FACT_SALES f
    INNER JOIN DIM_DATE d ON f.order_date_key = d.date_key
    GROUP BY d.year_num, d.month_num, d.year_month
)
SELECT
    year_month,
    total_orders,
    monthly_sales,
    monthly_profit,
    LAG(monthly_sales) OVER (ORDER BY year_num, month_num) AS prev_month_sales,
    ROUND(
        CASE
            WHEN LAG(monthly_sales) OVER (ORDER BY year_num, month_num) > 0
            THEN (
                (monthly_sales - LAG(monthly_sales) OVER (ORDER BY year_num, month_num))
                / LAG(monthly_sales) OVER (ORDER BY year_num, month_num)
            ) * 100
            ELSE NULL
        END,
        2
    ) AS mom_growth_pct,
    SUM(monthly_sales) OVER (
        PARTITION BY year_num
        ORDER BY month_num
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS ytd_running_sales
FROM monthly_sales
ORDER BY year_num, month_num;

-- 2. Top 3 Products per Category using ROW_NUMBER, RANK, and DENSE_RANK
WITH product_sales AS (
    SELECT
        p.category,
        p.product_key,
        p.product_name,
        ROUND(SUM(f.sales), 2)  AS total_sales,
        ROUND(SUM(f.profit), 2) AS total_profit
    FROM FACT_SALES f
    INNER JOIN DIM_PRODUCT p ON f.product_key = p.product_key
    GROUP BY p.category, p.product_key, p.product_name
),
ranked_products AS (
    SELECT
        category,
        product_key,
        product_name,
        total_sales,
        total_profit,
        ROW_NUMBER() OVER (PARTITION BY category ORDER BY total_sales DESC) AS rn,
        RANK()       OVER (PARTITION BY category ORDER BY total_sales DESC) AS rnk,
        DENSE_RANK() OVER (PARTITION BY category ORDER BY total_sales DESC) AS dense_rnk
    FROM product_sales
)
SELECT
    category,
    rn,
    rnk,
    dense_rnk,
    product_key,
    product_name,
    total_sales,
    total_profit
FROM ranked_products
WHERE rn <= 3
ORDER BY category, rn;

-- 3. Regional Contribution Percentage & Rank (Subquery + Window Function)
SELECT
    region,
    total_sales,
    total_profit,
    ROUND((total_sales / SUM(total_sales) OVER ()) * 100, 2) AS sales_share_pct,
    RANK() OVER (ORDER BY total_sales DESC) AS regional_rank
FROM (
    SELECT
        r.region,
        ROUND(SUM(f.sales), 2)  AS total_sales,
        ROUND(SUM(f.profit), 2) AS total_profit
    FROM FACT_SALES f
    INNER JOIN DIM_REGION r ON f.location_id = r.location_id
    GROUP BY r.region
) reg_summary
ORDER BY regional_rank;

-- 4. Customers Performing Above Overall Average Customer Spend (Subquery)
SELECT
    c.customer_id,
    c.customer_name,
    c.segment,
    COUNT(DISTINCT f.order_id) AS order_count,
    ROUND(SUM(f.sales), 2)     AS customer_total_sales
FROM FACT_SALES f
INNER JOIN DIM_CUSTOMER c ON f.customer_id = c.customer_id
GROUP BY c.customer_id, c.customer_name, c.segment
HAVING SUM(f.sales) > (
    SELECT AVG(cust_sales)
    FROM (
        SELECT SUM(sales) AS cust_sales
        FROM FACT_SALES
        GROUP BY customer_id
    )
)
ORDER BY customer_total_sales DESC
FETCH FIRST 20 ROWS ONLY;
