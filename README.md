# Sales Performance Analytics System

## 1. Project Overview

**Sales Performance Analytics System** is an end-to-end retail data analytics project built to transform raw, unvalidated sales CSV exports into clean structured data, store and analyze transactions using an **Oracle SQL** star schema, and deliver interactive business insights through **Power BI** and a **Streamlit** web dashboard.

---

## 2. Problem Statement

Retail sales exports often contain structural issues (mixed sheet sections, duplicate line items, stripped ZIP code leading zeros, whitespace artifacts, and product ID collisions) that distort KPI reporting. Meanwhile, high-revenue categories or states can hide net financial losses caused by aggressive discounting. This system provides a reproducible cleaning pipeline, relational warehouse, and BI/web reporting layer to uncover accurate revenue and profitability insights.

*(See [docs/problem_statement.md](docs/problem_statement.md) for full details.)*

---

## 3. Objectives

- Separate, clean, and validate raw retail sales records in Python while keeping the raw dataset unmodified.
- Design and document an Oracle SQL star schema (`FACT_SALES` + dimension tables) and analytical BI views.
- Define standardized business KPIs across Python, Oracle SQL, and Power BI DAX.
- Build an interactive Streamlit + Plotly web application for real-time filtering and insight exploration.
- Validate data quality, edge cases, and KPI reconciliation with automated `pytest` tests.

---

## 4. Technology Stack

- **Programming Language**: Python (`3.13+` tested)
- **Data Processing**: Pandas, NumPy
- **Database**: Oracle SQL (`oracledb` Python driver)
- **Business Intelligence**: Power BI Desktop (DAX & JSON theme)
- **Web Dashboard**: Streamlit, Plotly
- **Testing & Documentation**: Pytest, Markdown
- **Version Control**: Git & GitHub

---

## 5. Features

- **Automated ETL & Audit**: Splits trailing `People`/`Returns` rows from `Orders`, normalizes text, restores 5-digit ZIP codes, removes exact duplicates, disambiguates `Product ID` collisions via `Product Key`, and generates `reports/data_quality_report.md`.
- **Oracle SQL Star Schema**: 8 modular SQL scripts covering DDL, constraints, loading, basic/advanced window queries, Power BI views, and reconciliation checks.
- **Power BI Ready**: Complete DAX measure library (`powerbi/measures.dax`), custom color theme (`powerbi/theme.json`), and step-by-step build guide (`powerbi/dashboard_guide.md`).
- **Interactive Streamlit App**: KPI cards, monthly sales & profit trends, Top 10 products, regional & segment comparisons, sub-category profitability, filtered CSV export, and dynamic business insights.
- **Automated Validation**: 15 `pytest` tests checking schema, dates, numeric bounds, missing/empty edge cases, raw file SHA-256 integrity, and KPI reconciliation.

---

## 6. Project Architecture

```text
data/raw/superstore.csv (Unmodified Raw File)
   │
   ▼
Python Cleaning Pipeline (src/) ──► reports/data_quality_report.md
   │
   ▼
data/processed/superstore_cleaned.csv (9,993 rows × 22 cols)
   ├──► Oracle SQL Star Schema (sql/ + src/load_to_oracle.py) ──► Power BI (powerbi/)
   └──► Streamlit + Plotly Dashboard (app/app.py)
```

*(See [docs/project_architecture.md](docs/project_architecture.md) and [docs/kpi_definitions.md](docs/kpi_definitions.md).)*

---

## 7. Folder Structure

```text
sales-performance-analytics-system/
├── app/                         # Streamlit dashboard (app.py, data_service.py, charts.py)
├── data/
│   ├── processed/               # Cleaned CSV output (superstore_cleaned.csv)
│   └── raw/                     # Unmodified raw dataset (superstore.csv)
├── docs/                        # Data dictionary, architecture, KPI & testing docs
├── notebooks/                   # Jupyter notebooks for EDA
├── powerbi/                     # DAX measures, theme.json, and Power BI build guide
├── reports/                     # Data quality, validation, and business insights reports
├── screenshots/                 # Dashboard screenshots (added after local capture)
├── sql/                         # Oracle SQL scripts (01 through 08)
├── src/                         # Modular Python ETL, report generator, and Oracle loader
├── tests/                       # Automated pytest suite
├── .env.example                 # Environment variable template (no real credentials)
├── .gitignore                   # Excludes .env, .venv, caches, and temp files
├── README.md                    # Project documentation
└── requirements.txt             # Python dependencies
```

---

## 8. Installation Instructions

1. **Navigate to the project directory**:
   ```bash
   cd sales-performance-analytics-system
   ```

2. **Create and activate a virtual environment**:
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux**:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies**:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   - Copy `.env.example` to `.env` (`Copy-Item .env.example .env` on PowerShell or `cp .env.example .env` on bash).
   - Fill in your local Oracle SQL credentials in `.env` (never commit `.env` to Git).

---

## 9. How to Run Python Cleaning Scripts

Run the modular data cleaning pipeline from `sales-performance-analytics-system/`:

```bash
python -m src.run_cleaning
```

This generates:
- `data/processed/superstore_cleaned.csv` (`9,993` rows × `22` columns)
- `reports/data_quality_report.md`

---

## 10. Oracle SQL Setup Instructions

*(Requires an active Oracle Database instance such as Oracle XE / Oracle Database Free.)*

1. Ensure `.env` contains valid `ORACLE_HOST`, `ORACLE_PORT`, `ORACLE_SERVICE_NAME`, `ORACLE_USER`, and `ORACLE_PASSWORD`.
2. Execute the DDL scripts in order via SQL*Plus or Oracle SQL Developer:
   - `sql/01_create_tables.sql`
   - `sql/02_constraints.sql`
3. Load `data/processed/superstore_cleaned.csv` into `STG_SUPERSTORE_CLEANED`:
   ```bash
   python -m src.load_to_oracle
   ```
4. Populate star-schema tables, run analytical queries, create BI views, and validate totals:
   - `sql/03_load_data.sql`
   - `sql/04_basic_queries.sql`
   - `sql/05_joins_and_aggregations.sql`
   - `sql/06_advanced_analytics.sql`
   - `sql/07_create_views.sql`
   - `sql/08_data_validation.sql`

---

## 11. Power BI Setup Instructions

Follow the complete step-by-step guide in [powerbi/dashboard_guide.md](powerbi/dashboard_guide.md):
1. Open **Power BI Desktop** and load `data/processed/superstore_cleaned.csv` (or Oracle view `VW_POWERBI_SALES_DETAIL`).
2. Create the `Calendar` date table and DAX measures from [powerbi/measures.dax](powerbi/measures.dax).
3. Import the color theme from [powerbi/theme.json](powerbi/theme.json).
4. Build the KPI cards, slicers, monthly trend, Top 10 products, regional/category visuals, and drill-through page.

---

## 12. Streamlit Run Instructions

Launch the interactive web dashboard locally from `sales-performance-analytics-system/`:

```bash
streamlit run app/app.py
```

Then open the local URL printed in the terminal (by default `http://localhost:8501`).

---

## 13. Automated Testing

Run the full `pytest` verification suite from `sales-performance-analytics-system/`:

```bash
python -m pytest -v
```

*(See [docs/testing_documentation.md](docs/testing_documentation.md) for details on every test case.)*

---

## 14. Screenshots

Screenshots are intentionally omitted until you run the dashboards locally and capture real images in `screenshots/`:

- `screenshots/streamlit_overview.png` — *(Placeholder: capture Streamlit KPI & Trends view locally)*
- `screenshots/streamlit_regional_customers.png` — *(Placeholder: capture Regional & Customers tab locally)*
- `screenshots/powerbi_dashboard.png` — *(Placeholder: capture Power BI Desktop report after building `.pbix`)*

---

## 15. Future Improvements

- Load and analyze the separated `Returns` (`296` unique returned orders) and `People` (regional managers) lookup tables alongside `FACT_SALES`.
- Add automated forecasting (e.g., Prophet or ARIMA/ETS) for quarterly sales predictions in Streamlit.
- Containerize the Streamlit app and Oracle loader with Docker for one-command deployment.
- Add CI/CD (GitHub Actions) to automatically run `pytest` on every push.
