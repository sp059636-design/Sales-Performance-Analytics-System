# KPI Definitions — Sales Performance Analytics System

All KPIs below are defined consistently across Python (`app/data_service.py`), Oracle SQL (`sql/04_basic_queries.sql`, `sql/07_create_views.sql`), and Power BI (`powerbi/measures.dax`).

| KPI Name | Business Definition | Formula | Cleaned Dataset Baseline |
|---|---|---|---|
| **Total Sales** | Total net revenue across all valid order line items | `SUM(Sales)` | `$2,296,919.49` |
| **Total Orders** | Count of unique customer orders placed | `COUNT(DISTINCT Order ID)` | `5,009` |
| **Total Quantity** | Total number of product units sold | `SUM(Quantity)` | `37,871` |
| **Average Order Value (AOV)** | Average revenue generated per unique order | `Total Sales / Total Orders` | `$458.56` |
| **Total Profit** | Net profit (or loss) across all line items | `SUM(Profit)` | `$286,409.08` |
| **Profit Margin (%)** | Percentage of sales revenue retained as profit | `(Total Profit / Total Sales) * 100` | `12.47%` |
| **Previous Month Sales** | Total sales in the immediately preceding calendar month | `LAG(Monthly Sales)` / `DATEADD(..., -1, MONTH)` | Varies by month |
| **Monthly Sales Growth (%)** | Month-over-Month percentage change in sales | `((Current Month Sales - Prev Month Sales) / Prev Month Sales) * 100` | Varies by month |
| **Average Discount (%)** | Mean fractional discount applied across line items | `AVG(Discount) * 100` | `15.62%` |
