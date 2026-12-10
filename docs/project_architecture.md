# Project Architecture — Sales Performance Analytics System

## End-to-End Data Flow

```text
[ data/raw/superstore.csv (Unmodified Raw Source) ]
                        │
                        ▼
[ Python ETL & Cleaning Layer (src/) ]
  ├── data_loader.py       -> Separates Orders (9,994) from People & Returns (806)
  ├── data_cleaner.py      -> Normalizes text, zero-pads ZIPs, validates dates/types,
  │                           removes 1 duplicate, builds 1-to-1 Product Key
  └── report_generator.py  -> Outputs data quality audit
                        │
          ┌─────────────┴─────────────┐
          ▼                           ▼
[ data/processed/            [ reports/data_quality_report.md ]
  superstore_cleaned.csv ]
          │
          ├───────────────────────────────────────────┐
          ▼                                           ▼
[ Oracle SQL Warehouse (sql/ & src/load_to_oracle.py) ] [ Streamlit Web App (app/) ]
  ├── STG_SUPERSTORE_CLEANED                             ├── data_service.py (KPIs & Filters)
  ├── Star Schema: FACT_SALES + 4 DIM tables             ├── charts.py (Plotly visuals)
  └── BI Views: VW_POWERBI_SALES_DETAIL, etc.            └── app.py (Interactive UI)
          │
          ▼
[ Power BI Dashboard (powerbi/) ]
  └── measures.dax + theme.json + dashboard_guide.md
```

## Layer Responsibilities

1. **Ingestion & Validation Layer (`src/`)**: Keeps `data/raw/superstore.csv` immutable (verified by SHA-256 checksum) and outputs `data/processed/superstore_cleaned.csv`.
2. **Relational Warehouse Layer (`sql/`)**: Organizes data into a 5-table Star Schema (`FACT_SALES`, `DIM_PRODUCT`, `DIM_CUSTOMER`, `DIM_REGION`, `DIM_DATE`) with primary keys, foreign keys, check constraints, indexes, and Power BI views.
3. **BI & Web Presentation Layers (`powerbi/`, `app/`)**: Delivers executive KPIs, monthly trends, product rankings, regional comparisons, and interactive filtering.
4. **Quality Assurance Layer (`tests/`, `reports/`)**: Automated `pytest` suite verifying data integrity, edge cases, and KPI reconciliation.
