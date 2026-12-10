# Power BI Dashboard Build Guide — Sales Performance Analytics System

*(Note: A `.pbix` binary file is created interactively by Power BI Desktop and is not generated programmatically here. Follow this step-by-step guide to build the exact report using either `data/processed/superstore_cleaned.csv` or the Oracle SQL view `VW_POWERBI_SALES_DETAIL`.)*

---

## 1. Data Connection & Modeling

### Option A: Connect via Cleaned CSV (Fastest Local Setup)
1. Open **Power BI Desktop** → **Home** → **Get Data** → **Text/CSV**.
2. Select `data/processed/superstore_cleaned.csv`.
3. In **Power Query Editor**:
   - Confirm `Postal Code` stays **Text** (so 5-digit codes like `06488` keep leading zeros).
   - Confirm `Order Date` and `Ship Date` are **Date** (`YYYY-MM-DD`).
   - Confirm `Sales`, `Discount`, `Profit` are **Decimal Number** and `Quantity`, `Row ID` are **Whole Number**.
4. Click **Close & Apply**.

### Option B: Connect via Oracle SQL Views
1. **Home** → **Get Data** → **Oracle database** (requires Oracle Client / ODAC configured).
2. Connect using your local Oracle host/service name and import `VW_POWERBI_SALES_DETAIL` (or import `FACT_SALES` + `DIM_PRODUCT`, `DIM_CUSTOMER`, `DIM_REGION`, `DIM_DATE` for a star schema).

### Create the Calendar Table & Relationship
1. Go to **Modeling** → **New Table** and paste the `Calendar` DAX expression from `powerbi/measures.dax`.
2. Right-click `Calendar` → **Mark as date table** → select `Calendar[Date]`.
3. In **Model view**, create a **1-to-Many** relationship from `Calendar[Date]` to `'superstore_cleaned'[Order Date]`.

---

## 2. Apply Theme & Create DAX Measures

1. Apply theme: **View** → **Themes (dropdown)** → **Browse for themes** → select `powerbi/theme.json`.
2. Create a dedicated `_Measures` table (**Home** → **Enter Data** → name it `_Measures`) and create each measure from `powerbi/measures.dax`:
   - `Total Sales` (Currency `$#,##0.00`) → expected un-filtered baseline: **`$2,296,919.49`**
   - `Total Orders` (Whole Number `#,##0`) → expected baseline: **`5,009`**
   - `Total Quantity` (Whole Number `#,##0`) → expected baseline: **`37,871`**
   - `Average Order Value` (Currency `$#,##0.00`) → expected baseline: **`$458.56`**
   - `Total Profit` (Currency `$#,##0.00`) → expected baseline: **`$286,409.08`**
   - `Profit Margin` (Percentage `0.00%`) → expected baseline: **`12.47%`**
   - `Previous Month Sales` (Currency `$#,##0.00`)
   - `Monthly Sales Growth` (Percentage `+0.0%;-0.0%;0.0%`)

---

## 3. Recommended Dashboard Layout (16:9 Canvas)

### Top Header & KPI Row
- **Title Banner**: *"Sales Performance Analytics Dashboard (2015–2018)"*
- **KPI Cards (5 across top)**:
  1. **Total Sales** (with `Monthly Sales Growth` as callout/reference label)
  2. **Total Orders**
  3. **Total Quantity**
  4. **Average Order Value**
  5. **Total Profit** (with `Profit Margin` as reference label)

### Left Sidebar / Top Slicer Panel
Add **4 Slicers** synced across pages:
1. **Region** (`West`, `East`, `Central`, `South`) — Tile or Dropdown
2. **Category** (`Technology`, `Furniture`, `Office Supplies`) — Tile or Dropdown
3. **Order Date** (`Calendar[Date]`) — Between Date Range Slider
4. **Segment** (`Consumer`, `Corporate`, `Home Office`) — Tile or Dropdown

### Main Visualizations Grid
1. **Monthly Sales Trend (Line Chart)**
   - **X-axis**: `Calendar[Year-Month]` (sorted by `Calendar[Date]`)
   - **Y-axis**: `[Total Sales]` (and optional secondary line `[Previous Month Sales]`)
   - **Tooltip**: Add `[Total Profit]`, `[Profit Margin]`, `[Monthly Sales Growth]`, `[Total Orders]`
2. **Top 10 Products by Sales (Clustered Bar Chart)**
   - **Y-axis**: `superstore_cleaned[Product Name]`
   - **X-axis**: `[Total Sales]`
   - **Filter pane**: `Product Name` → **Top N = 10** by `[Total Sales]`
   - **Tooltip**: `[Total Profit]`, `[Profit Margin]`, `[Total Quantity]`
3. **Regional Sales Comparison (Clustered Column Chart)**
   - **X-axis**: `superstore_cleaned[Region]`
   - **Y-axis**: `[Total Sales]` and `[Total Profit]`
   - **Data labels**: On
4. **Category-Wise Sales (Donut Chart)**
   - **Legend**: `superstore_cleaned[Category]`
   - **Values**: `[Total Sales]`
   - **Detail labels**: Category + Percent of total
5. **Sales by Customer Segment (Horizontal Bar / Donut Chart)**
   - **Axis / Legend**: `superstore_cleaned[Segment]`
   - **Values**: `[Total Sales]`
   - **Tooltip**: `[Total Orders]`, `[Average Order Value]`, `[Total Profit]`
6. **Sales & Profit Analysis Table / Matrix**
   - **Rows**: `Category` → `Sub-Category` (expandable hierarchy)
   - **Values**: `[Total Sales]`, `[Total Profit]`, `[Profit Margin]`, `[Total Quantity]`, `[Average Discount]`
   - **Conditional Formatting**: Background/font color on `[Total Profit]` and `[Profit Margin]` to highlight low-margin sub-categories (such as `Tables` and `Bookcases`).

---

## 4. Tooltips & Drill-Through Setup

- **Custom Report Tooltip Page**:
  1. Create a hidden page named `TT_Product_Details` (Page Size → **Tooltip**).
  2. Add KPI cards for `[Total Sales]`, `[Total Profit]`, `[Profit Margin]`, and `[Average Discount]`.
  3. Enable **Tooltip** on `Page information` and attach it to the Top 10 Products and Sub-Category visuals.
- **Drill-Through Page**:
  1. Create a second page named `Region & State Drillthrough`.
  2. Drag `superstore_cleaned[Region]` and `superstore_cleaned[Category]` into the **Drill through** fields well.
  3. Add a State-level Filled Map / Bar Chart and a detailed Order-ID matrix so users can right-click any Region or Category and drill into state/city performance.
