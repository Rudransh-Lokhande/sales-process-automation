# Sales Process Automation

**Self-initiated analytics project** · Python · SQL (SQLite) · Apr–May 2026

Automates the weekly sales operations workflow for a B2B company using the
Maven Analytics CRM Sales Opportunities dataset (8,800 deals, 4 tables).
Replaces a manual CSV review process with a repeatable Python + SQL pipeline
that cleans data, surfaces process gaps, and generates a reporting dashboard.

## What it does

```
data/raw/*.csv  →  load_data.py  →  clean_data.py  →  generate_report.py
    (4 CSVs)        (database)       (audit + fix)      (HTML dashboard)
```

1. **Loads** 4 CSV files into a structured SQLite database
2. **Cleans** the data — fixes a sector typo affecting 12 accounts,
   flags 1,425 deals missing a linked account
3. **Audits** with 7 SQL queries translating real business questions
   into technical specs (win rate by sector, revenue by product, etc.)
4. **Reports** — generates a single HTML dashboard with 4 charts and
   KPI cards, auto-stamped with the generation time

## Key findings from the data

| Metric | Value |
|---|---|
| Total opportunities | 8,800 |
| Total revenue (Won deals) | $10,005,534 |
| Overall win rate | 63.2% |
| Data quality issues flagged | 1,425 |
| Top agent revenue (Darcel Schlecht) | $1,153,214 |
| Sector typo corrected (`technolgy`) | 12 accounts fixed |

## How to run

```powershell
# First time setup
python -m venv venv
venv\Scripts\Activate.ps1
pip install matplotlib

# Run the full pipeline (one command)
python src/run_pipeline.py
```

Then open `reports/sales_report.html` in your browser.

## Project structure

```
sales-process-automation/
├── data/
│   ├── raw/              4 source CSV files (Maven Analytics CRM dataset)
│   └── processed/        sales_ops.db  (built by the pipeline)
├── sql/
│   ├── schema.sql        table definitions
│   └── audit_queries.sql 7 business questions translated to SQL
├── src/
│   ├── load_data.py      load CSVs → database
│   ├── clean_data.py     fix typos, flag issues, log to data_quality_log
│   ├── run_audits.py     run all 7 audit queries and print results
│   ├── generate_report.py HTML dashboard with charts
│   └── run_pipeline.py   orchestrator — runs everything in order
├── reports/
│   └── sales_report.html generated dashboard (open in browser)
└── docs/
    └── case_study.md     full write-up for portfolio and interviews
```

## Tech used

Python (standard library + sqlite3 + matplotlib) · SQL (SQLite)