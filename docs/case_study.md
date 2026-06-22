# Case Study: Sales Process Automation

**Project type:** Self-initiated analytics project  
**Dataset:** Maven Analytics — CRM Sales Opportunities (public)  
**Tools:** Python, SQL (SQLite), matplotlib  
**Timeline:** Apr–May 2026  

---

## The problem I set out to solve

Sales teams generate operational mess that nobody catches until it causes a
real problem — deals with no account linked, sector names misspelled, revenue
figures that don't add up. Most companies catch this through manual weekly
reviews of CRM exports, which are slow, inconsistent, and don't scale.

I built this project to practice the full workflow of automating that process:
from raw CSV files to a structured database, to SQL audits that answer real
business questions, to a report a sales leader could actually read.

---

## The data

Four CSV files from the Maven Analytics CRM dataset — a fictional B2B
computer hardware company:

- `sales_pipeline.csv` — 8,800 rows, one per sales opportunity
- `accounts.csv` — 85 customer companies with sector, revenue, employee count
- `products.csv` — 7 products in the catalog
- `sales_teams.csv` — 35 sales agents and their managers

---

## Real data quality issues I found

I didn't invent these — they were sitting in the source data:

**1. A sector typo: `"technolgy"` instead of `"technology"`**
Affected 12 accounts. In any sector-level analysis — win rate by industry,
territory planning — these 12 accounts would have been silently excluded
from the technology bucket and shown as their own phantom category.
Fixed with a targeted SQL UPDATE, confirmed with a before/after count.

**2. 1,425 deals (16%) with no account linked**
All stuck in early stages (Engaging or Prospecting). These deals cannot be
assigned to a territory, included in account-level forecasting, or matched
to a sector for win rate analysis. Flagged in a `data_quality_log` table
and surfaced in the report dashboard with a warning banner.

---

## Translating business questions into SQL

The audit queries in `sql/audit_queries.sql` are written the way requests
actually arrive — as plain English from a manager — then translated into
precise technical specs. A few examples:

| Business question | What the SQL does |
|---|---|
| "Which deals have gone quiet?" | Filter for Engaging/Prospecting with no account |
| "What's our win rate by sector?" | JOIN pipeline to accounts, GROUP BY sector |
| "Who are the top agents by revenue?" | SUM close_value WHERE Won, ORDER DESC |
| "Are any Won deals missing a close date?" | COUNT WHERE Won AND close_date is empty |

---

## Key findings

- **$10,005,534** total revenue from 4,238 won deals
- **63.2%** overall win rate across closed deals
- **Marketing sector** has the highest win rate at 59.9%;
  **finance** the lowest at 55.3% — a 4.6 point gap worth investigating
- **GTXPro** drives 35% of all won revenue despite not being the
  highest volume product — a pricing/margin story worth flagging
- **Darcel Schlecht** closed $1,153,214 — nearly 2.5× the second-best
  agent's revenue. Could signal an outlier performer or a data issue
  worth verifying

---

## What I'd do differently with real production access

- Schedule `run_pipeline.py` as a weekly cron job instead of running manually
- Pull directly from a CRM API (Salesforce, HubSpot) instead of CSV exports
- Add email or Slack alerts when high-severity issues are found
- Track how long flagged issues take to get resolved by the owning team
- Move from SQLite to PostgreSQL for concurrent multi-analyst access
- Add unit tests around the cleaning logic so regressions get caught

---

