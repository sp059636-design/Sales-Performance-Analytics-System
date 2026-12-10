# Data Quality Report — Sales Performance Analytics System

## 1. Overview & File Integrity

- **Raw Input File**: `data/raw/superstore.csv` (preserved unmodified)
- **Raw SHA-256 (Before)**: `af443ca30d732c886f7a1d603f9492f98e9a88c268d47cbc146fe758b1f5d65d`
- **Raw SHA-256 (After)**: `af443ca30d732c886f7a1d603f9492f98e9a88c268d47cbc146fe758b1f5d65d`
- **Cleaned Output File**: `data/processed/superstore_cleaned.csv`

---

## 2. Row & Column Summary

| Metric | Count | Notes |
|---|---:|---|
| **Original Raw CSV Rows** | 10,800 | Includes `9,994` 21-column Orders rows + `806` trailing 2-column rows |
| **Original Orders Section Rows** | 9,994 | Main 21-column retail sales dataset |
| **Trailing Non-Order Rows Excluded** | 806 | `People` section (4 rows) and `Returns` section (800 rows / 296 unique returned orders) |
| **Exact Duplicate Sales Rows Removed** | 1 | Duplicate business records ignoring `Row ID` |
| **Invalid Order Records Removed** | 0 | Invalid dates or non-positive Sales/Quantity |
| **Final Cleaned Sales Rows** | 9,993 | `22` columns (`21` original columns + `Product Key`) |

---

## 3. Duplicate Records Analysis

- **Exact duplicate order records removed (ignoring `Row ID`)**: `1`
- Removed `Row ID` `3407` (`Order ID`: `US-2015-150119`, `Product ID`: `FUR-CH-10002965`, `Sales`: `281.3720`, `Quantity`: `2`, `Profit`: `-12.0588`).
- **Non-duplicate `(Order ID, Product ID)` pairs retained**: `7` additional line-item pairs share the same `(Order ID, Product ID)` but have different `Quantity`, `Sales`, and `Profit` values, so they were preserved as valid separate order lines.

---

## 4. Missing Values (Before vs. After Cleaning)

| Column | Missing in Full Raw CSV (10,800 rows) | Missing in Raw Orders (9,994 rows) | Missing After Cleaning (9,993 rows) |
|---|---:|---:|---:|
| `Row ID` | 0 | 0 | 0 |
| `Order ID` | 0 | 0 | 0 |
| `Order Date` | 806 | 0 | 0 |
| `Ship Date` | 806 | 0 | 0 |
| `Ship Mode` | 806 | 0 | 0 |
| `Customer ID` | 806 | 0 | 0 |
| `Customer Name` | 806 | 0 | 0 |
| `Segment` | 806 | 0 | 0 |
| `Country` | 806 | 0 | 0 |
| `City` | 806 | 0 | 0 |
| `State` | 806 | 0 | 0 |
| `Postal Code` | 817 | 11 | 11 |
| `Region` | 806 | 0 | 0 |
| `Product ID` | 806 | 0 | 0 |
| `Category` | 806 | 0 | 0 |
| `Sub-Category` | 806 | 0 | 0 |
| `Product Name` | 806 | 0 | 0 |
| `Sales` | 806 | 0 | 0 |
| `Quantity` | 806 | 0 | 0 |
| `Discount` | 806 | 0 | 0 |
| `Profit` | 806 | 0 | 0 |
| `Product Key` *(added)* | N/A | N/A | 0 |

- **Why 11 `Postal Code` values remain missing**: All `11` missing postal codes belong to `Burlington, Vermont`, which spans multiple ZIP codes (`05401`–`05408`). In accordance with data integrity rules, missing postal codes were **not** guessed or invented.

---

## 5. Invalid Records, Dates, Quantities & Profit Check

- **Invalid `Order Date` count**: `0` (standardized from `M/D/YYYY` to ISO `YYYY-MM-DD`)
- **Invalid `Ship Date` count**: `0` (standardized from `M/D/YYYY` to ISO `YYYY-MM-DD`)
- **Orders with `Ship Date < Order Date`**: `0`
- **Invalid or non-positive `Sales` (`<= 0`)**: `0` invalid, `0` non-positive
- **Invalid or non-positive `Quantity` (`<= 0`)**: `0` invalid, `0` non-positive
- **Invalid records removed**:
- `0` invalid order rows removed (all order dates, ship dates, sales, and quantities were valid).
- **Negative and Zero `Profit` Values (Retained)**:
  - **Negative `Profit` (`< 0`) rows**: `1,870` (preserved because they represent genuine financial losses, mainly on heavily discounted orders)
  - **Zero `Profit` (`== 0`) rows**: `65` (preserved as valid break-even transactions)

---

## 6. Total Sales & Financial Summary (Before vs. After Cleaning)

| Metric | Before Cleaning (9,994 Orders) | After Cleaning (9,993 Orders) | Difference |
|---|---:|---:|---:|
| **Total Sales (USD)** | 2,297,200.8603 | 2,296,919.4883 | -281.3720 |
| **Total Quantity (Units)** | 37,873 | 37,871 | -2 |
| **Total Profit (USD)** | 286,397.0217 | 286,409.0805 | 12.0588 |

*(The exact `-281.3720` change in Total Sales corresponds solely to removing the 1 duplicate `Row ID` `3407` record.)*

---

## 7. Summary of All Cleaning Decisions

1. **Separated non-sales sections safely**: Detected `806` trailing 2-column rows (`People` and `Returns`) at the end of `data/raw/superstore.csv` and excluded them from the sales table instead of treating them as sales rows with 19 missing columns.
2. **Removed exact duplicate line item**: Dropped `1` exact duplicate row (`Row ID` `3407`, `Order ID` `US-2015-150119`) while preserving `7` distinct-quantity `(Order ID, Product ID)` pairs.
3. **Normalized text whitespace**: Replaced non-breaking spaces (`\xa0`) with standard spaces, collapsed extra whitespace, and trimmed leading/trailing spaces across `257` text cells (primarily in `Product Name`).
4. **Restored leading zeros on US Postal Codes**: Formatted `438` 4-digit East Coast ZIP codes as 5-character zero-padded strings (`zfill(5)`), while keeping `11` missing `Burlington, Vermont` postal codes as empty/missing rather than inventing data.
5. **Standardized dates and data types**: Converted `Order Date` and `Ship Date` to ISO `YYYY-MM-DD`, `Row ID` and `Quantity` to `int64`, and `Sales`, `Discount`, and `Profit` to `float64`.
6. **Preserved negative & zero `Profit` values**: Kept all `1,870` loss-making and `65` break-even transactions for accurate profitability analysis.
7. **Did not invent `Unit Price`**: Because `Unit Price` is not present in the raw dataset, no synthetic `Unit Price` column was fabricated.
8. **Handled `Product ID` collisions via `Product Key`**: Observed `32` `Product ID`s mapping to multiple `Product Name`s (and `16` `Product Name`s mapping to multiple `Product ID`s). Kept original `Product ID` and `Product Name` unchanged and added a deterministic 1-to-1 `Product Key` column (`1,894` unique keys) for downstream Oracle SQL and Power BI modeling.
