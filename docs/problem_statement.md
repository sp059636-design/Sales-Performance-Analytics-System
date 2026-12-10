# Problem Statement — Sales Performance Analytics System

## Business Context

Retail and e-commerce businesses generate thousands of order line-item records across multiple product categories, geographic regions, shipping tiers, and customer segments. When transactional records sit in raw, unvalidated CSV exports, decision-makers struggle to answer fundamental operational questions accurately:

- Which regions, states, and customer segments generate the highest revenue and profit?
- Which product sub-categories appear successful by sales volume yet actually lose money due to heavy discounting?
- How do sales and profit fluctuate across months and years?
- How can raw, multi-sheet CSV exports be cleaned reproducibly before feeding a relational data warehouse and BI dashboards?

## Challenges in the Raw Dataset (`data/raw/superstore.csv`)

1. **Structural Contamination**: The raw CSV mixes `9,994` sales order rows (`21` columns) with `806` trailing `People` and `Returns` rows (`2` columns).
2. **Duplicate & Identifier Collisions**: An exact duplicate transaction (`Row ID` `3407`) inflates sales by `$281.37`, and `32` `Product ID` values map to multiple distinct `Product Name`s.
3. **Formatting & Missing Values**: `438` US East Coast ZIP codes lost their leading zero, `257` product names contain non-breaking space (`\xa0`) artifacts, and `11` Burlington, Vermont rows lack postal codes.
4. **Hidden Losses**: `1,870` cleaned transactions have negative profit, concentrated in discounted Furniture (`Tables`, `Bookcases`) and specific states (`Texas`, `Pennsylvania`).

## Proposed Solution

Build a modular, end-to-end **Sales Performance Analytics System** combining:
1. Automated Python/Pandas/NumPy data cleaning and quality reporting.
2. An Oracle SQL Star Schema (`FACT_SALES` + `DIM_PRODUCT`, `DIM_CUSTOMER`, `DIM_REGION`, `DIM_DATE`) with analytical views.
3. A Power BI executive dashboard design (`measures.dax`, `theme.json`, and build guide).
4. An interactive Streamlit + Plotly web application for self-service exploration.
