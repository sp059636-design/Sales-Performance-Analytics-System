# Final Validation & Reconciliation Report

## 1. Execution Scope & Environment Status

| Component | Execution Status | Notes |
|---|---|---|
| **Python Cleaning Pipeline** (`src/run_cleaning.py`) | **Executed & Verified** | Ran in `.venv` (Python 3.13.14, Pandas 3.1.2, NumPy 2.5.5) |
| **Automated Test Suite** (`tests/`) | **Executed & Verified** | Ran via `pytest` covering cleaning, edge cases, aggregations, and dashboard logic |
| **Streamlit Dashboard** (`app/app.py`) | **Verified Startup & Service Logic** | Verified local HTTP startup and data/chart helpers |
| **Oracle SQL Scripts** (`sql/*.sql`) | **Not Executed (Unverified)** | `sqlplus` / Oracle Database instance is not installed in this local environment; scripts reviewed for syntax/schema consistency |
| **Power BI Desktop** (`.pbix`) | **Not Executed (Manual Build Guide)** | Created `powerbi/measures.dax`, `powerbi/theme.json`, and `powerbi/dashboard_guide.md`; no `.pbix` binary generated without Power BI Desktop |

---

## 2. Data Reconciliation Results

| Layer / Source | Total Sales (USD) | Total Orders | Total Quantity | Total Profit (USD) | Variance vs. Python Cleaned |
|---|---:|---:|---:|---:|---:|
| **Raw CSV Orders (`9,994` rows)** | `2,297,200.8603` | `5,009` | `37,873` | `286,397.0217` | Baseline before removing `1` duplicate (`Row ID` `3407`) |
| **Python Cleaned CSV (`9,993` rows)** | `2,296,919.4883` | `5,009` | `37,871` | `286,409.0805` | `0.0000%` (Reference) |
| **Streamlit Service (`app/data_service.py`)** | `2,296,919.4883` | `5,009` | `37,871` | `286,409.0805` | `0.0000%` (Within `0.1%` tolerance) |
| **Regional Sum (`4` regions)** | `2,296,919.4883` | `—` | `37,871` | `286,409.0805` | `0.0000%` |
| **Category Sum (`3` categories)** | `2,296,919.4883` | `—` | `37,871` | `286,409.0805` | `0.0000%` |
| **Monthly Trend Sum (`48` months)** | `2,296,919.4883` | `—` | `—` | `286,409.0805` | `0.0000%` |
| **Oracle SQL (`FACT_SALES` / Views)** | *Pending local DB execution* | *Pending* | *Pending* | *Pending* | *Run `sql/08_data_validation.sql` after load* |
| **Power BI Desktop (`measures.dax`)** | *Pending manual `.pbix` import* | *Pending* | *Pending* | *Pending* | *Compare KPI cards against `2,296,919.49` baseline* |

---

## 3. Raw File Integrity & Security Checks

- **Raw Dataset Preserved**: `data/raw/superstore.csv` SHA-256 checksum remains `af443ca30d732c886f7a1d603f9492f98e9a88c268d47cbc146fe758b1f5d65d`.
- **No Hardcoded Secrets**: Oracle credentials are read strictly via environment variables (`.env`), and `.env` is excluded by `.gitignore`.
- **Parent Workspace Untouched**: All files reside strictly within `sales-performance-analytics-system/`.
