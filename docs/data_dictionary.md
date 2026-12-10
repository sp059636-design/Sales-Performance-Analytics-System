# Data Dictionary — Sales Performance Analytics System

## 1. Dataset Description

- **Dataset Name**: Sample Superstore Sales Dataset (`superstore.csv`)
- **Local Raw File Path**: `data/raw/superstore.csv` (preserved unmodified)
- **File Size**: 2,304,566 bytes (~2.20 MiB)
- **SHA-256 Checksum**: `af443ca30d732c886f7a1d603f9492f98e9a88c268d47cbc146fe758b1f5d65d`
- **File Encoding**: UTF-8 with BOM (`utf-8-sig`)
- **Domain**: Retail / E-commerce sales transactions across the United States (`2015-01-03` to `2018-12-30` order dates; `2015-01-07` to `2019-01-05` ship dates)
- **Raw File Dimensions**:
  - **Total data rows in raw CSV**: `10,800` rows (plus 1 header row)
  - **Total columns in header**: `21` columns
  - **Important Structural Note**: Rows `1–9,994` (`9,994` rows) contain the 21-column `Orders` transaction table. Rows `9,995–10,800` (`806` trailing rows) contain 2-column data from two additional sheets concatenated into the bottom of the CSV (`People`: 5 rows, `Returns`: 801 rows).

---

## 2. Dataset Source & License

- **Primary Download Source (GitHub)**:
  - Repository: `https://github.com/leonism/sample-superstore`
  - Raw CSV URL: `https://raw.githubusercontent.com/leonism/sample-superstore/master/data/superstore.csv`
- **Canonical Reference (Kaggle)**:
  - `https://www.kaggle.com/datasets/vivek468/superstore-dataset-final` (originally derived from Tableau's *Sample - Superstore* training dataset)
- **License & Usage Permissions**:
  - The `leonism/sample-superstore` GitHub repository does not include a formal open-source license file (such as MIT or Apache-2.0); its `README.md` invites learners to download and use the files for educational EDA practice.
  - The underlying Tableau *Sample - Superstore* dataset is synthetic/sample retail data distributed widely for educational, portfolio, and analytical learning purposes (also listed on Kaggle under `Other (specified in description)` / `GPL-2.0` variants for educational use).

---

## 3. Column Definitions, Data Types & Missing Values

The table below describes all **21 columns** of the main `Orders` table (`9,994` rows), along with missing-value counts across both the Orders section and the full `10,800`-row raw CSV (when parsed as a 21-column table).

| # | Column Name | Definition | Observed Raw Type | Recommended Clean / SQL Type | Unique Values (Orders) | Missing (Orders: 9,994) | Missing (Full CSV: 10,800) |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | `Row ID` | Sequential record identifier for each line item (1 to 9,994 in Orders; contains text markers in trailing rows) | `integer` (Orders) / `string` (Full) | `NUMBER(10)` | 9,994 | 0 | 0 |
| 2 | `Order ID` | Unique order reference code (e.g., `CA-2017-152156`); multiple line items can share one Order ID | `string` | `VARCHAR2(20)` | 5,009 | 0 | 0 |
| 3 | `Order Date` | Date the customer placed the order (`M/D/YYYY` format) | `date` (`%m/%d/%Y`) | `DATE` | 1,236 | 0 | 806 |
| 4 | `Ship Date` | Date the order was shipped (`M/D/YYYY` format) | `date` (`%m/%d/%Y`) | `DATE` | 1,334 | 0 | 806 |
| 5 | `Ship Mode` | Shipping tier selected (`Standard Class`, `Second Class`, `First Class`, `Same Day`) | `string` | `VARCHAR2(30)` | 4 | 0 | 806 |
| 6 | `Customer ID` | Unique identifier assigned to each customer (e.g., `CG-12520`) | `string` | `VARCHAR2(20)` | 793 | 0 | 806 |
| 7 | `Customer Name` | Full name of the customer | `string` | `VARCHAR2(100)` | 793 | 0 | 806 |
| 8 | `Segment` | Customer market segment (`Consumer`, `Corporate`, `Home Office`) | `string` | `VARCHAR2(30)` | 3 | 0 | 806 |
| 9 | `Country` | Country of the customer (`United States` for all order rows) | `string` | `VARCHAR2(50)` | 1 | 0 | 806 |
| 10 | `City` | Delivery city name | `string` | `VARCHAR2(100)` | 531 | 0 | 806 |
| 11 | `State` | Delivery US state name (48 states + District of Columbia) | `string` | `VARCHAR2(50)` | 49 | 0 | 806 |
| 12 | `Postal Code` | US ZIP/postal code of the delivery address | `integer` (missing 11) | `VARCHAR2(10)` (preserve leading zeros) | 630 | 11 | 817 |
| 13 | `Region` | Geographic sales region (`West`, `East`, `Central`, `South`) | `string` | `VARCHAR2(20)` | 4 | 0 | 806 |
| 14 | `Product ID` | Unique product catalog identifier (e.g., `FUR-BO-10001798`) | `string` | `VARCHAR2(30)` | 1,862 | 0 | 806 |
| 15 | `Category` | Top-level product category (`Office Supplies`, `Furniture`, `Technology`) | `string` | `VARCHAR2(50)` | 3 | 0 | 806 |
| 16 | `Sub-Category` | Detailed product sub-category (17 values, e.g., `Chairs`, `Phones`, `Binders`) | `string` | `VARCHAR2(50)` | 17 | 0 | 806 |
| 17 | `Product Name` | Descriptive name of the product | `string` | `VARCHAR2(255)` | 1,850 | 0 | 806 |
| 18 | `Sales` | Total line-item sales revenue in USD (after discount) | `float` | `NUMBER(12, 4)` | 5,825 | 0 | 806 |
| 19 | `Quantity` | Number of units sold in the line item | `integer` | `NUMBER(10)` | 14 | 0 | 806 |
| 20 | `Discount` | Fractional discount rate applied (`0.00` to `0.80`) | `float` | `NUMBER(5, 2)` | 12 | 0 | 806 |
| 21 | `Profit` | Net profit or loss in USD for the line item (negative values indicate losses) | `float` | `NUMBER(12, 4)` | 7,287 | 0 | 806 |

### Note on Requested Fields vs. Available Columns
- **Present directly**: `Order ID`, `Order Date`, `Product ID`, `Product Name`, `Category` (+ `Sub-Category`), `Quantity`, `Sales` (Sales Amount), `Region` (+ `Country`, `State`, `City`, `Postal Code`), `Customer ID` (+ `Customer Name`, `Segment`).
- **Not present directly**: `Unit Price` is not included as a raw column. During the cleaning/feature-engineering stage, effective unit price can be computed from `Sales`, `Quantity`, and `Discount` if needed.

### Trailing Concatenated Sections in Raw CSV (Rows 9,995–10,800)
- **Lines 9,996–10,000 (5 rows, 2 columns)**: `Person`, `Region` — Regional manager lookup table (`West`, `East`, `Central`, `South`).
- **Lines 10,001–10,801 (801 rows, 2 columns)**: `Returned`, `Order ID` — Returned orders log (1 header row + 800 `Yes` entries, containing 504 duplicate rows because multi-item returned orders were exported multiple times).

---

## 4. Numeric & Date Summary (Orders Section: 9,994 Rows)

- **Order Date**: `9,994` valid dates (`%m/%d/%Y`), `0` invalid dates, ranging from `2015-01-03` to `2018-12-30`.
- **Ship Date**: `9,994` valid dates (`%m/%d/%Y`), `0` invalid dates, ranging from `2015-01-07` to `2019-01-05`.
- **Date Consistency**: `0` rows have `Ship Date < Order Date`.
- **Original Total Sales**: **`2,297,200.8603`** (min: `0.444`, max: `22,638.48`, mean: `229.8580`).
- **Total Quantity**: **`37,873`** units (min: `1`, max: `14`, mean: `3.7896`).
- **Total Profit**: **`286,397.0217`** (min: `-6,599.978`, max: `8,399.976`, mean: `28.6569`).
- **Discount**: min `0`, max `0.8`, mean `0.1562` (`4,798` rows have `Discount == 0`).

---

## 5. Data Quality Observations (No Cleaning Applied Yet)

1. **Multi-Table Concatenation in Raw CSV (Critical)**: The raw CSV contains `806` trailing 2-column rows (`People` and `Returns`) appended below the `9,994` `Orders` rows. When loaded as a flat table, these create `806` structural rows with missing values across columns 3–21. In Stage 3 (Data Cleaning), these should be cleanly separated into `orders`, `people`, and `returns` datasets rather than discarded blindly.
2. **Missing Postal Codes**: `11` rows in `Orders` are missing `Postal Code` — all `11` belong to `Burlington, Vermont` (Rows `2235, 5275, 8799, 9147–9149, 9387–9390, 9742`).
3. **Postal Code Formatting**: `Postal Code` is stored as numeric integers (`5401` instead of `05401`), stripping leading zeros on East Coast ZIP codes; it should be stored as zero-padded text (`VARCHAR2`) in SQL.
4. **Duplicate Records**:
   - `0` exact full-row duplicates inside the `9,994` `Orders` rows (and `0` duplicate `Row ID`s).
   - `1` duplicate transaction when ignoring `Row ID`: Order `US-2015-150119` (`FUR-CH-10002965`, `Sales = 281.372`, `Quantity = 2`, `Profit = -12.0588`) appears twice with consecutive `Row ID`s.
   - `8` duplicate `(Order ID, Product ID)` pairs exist in `Orders` (same product appearing twice in the same order, sometimes with different quantities/discounts).
   - `504` exact full-row duplicates exist inside the trailing `Returns` section (`800` data rows representing `296` unique returned `Order ID`s).
5. **Product ID to Product Name Consistency**: `32` distinct `Product ID` values map to more than one `Product Name` (`1,862` unique `Product ID`s vs `1,850` unique `Product Name`s). This must be handled carefully before creating a normalized `PRODUCTS` dimension table in Oracle SQL so primary key constraints do not fail.
6. **Negative / Zero Values**:
   - **Quantity**: `0` negative values, `0` zero values.
   - **Sales**: `0` negative values, `0` zero values.
   - **Profit**: `1,871` negative values (real business losses, primarily on discounted orders) and `65` zero-profit rows. These are valid business values, not data errors.
7. **Whitespace & Encoding**: `0` leading/trailing whitespace issues detected in the `9,994` order rows; file uses UTF-8 with BOM (`utf-8-sig`).
