-- schema.sql
-- Defines the database structure that mirrors our 4 CSV files.

DROP TABLE IF EXISTS sales_pipeline;
DROP TABLE IF EXISTS accounts;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS sales_teams;

-- One row per customer company
CREATE TABLE accounts (
    account             TEXT PRIMARY KEY,
    sector              TEXT,
    year_established    INTEGER,
    revenue             REAL,
    employees           INTEGER,
    office_location     TEXT,
    subsidiary_of       TEXT
);

-- One row per product
CREATE TABLE products (
    product             TEXT PRIMARY KEY,
    series              TEXT,
    sales_price         REAL
);

-- One row per sales agent
CREATE TABLE sales_teams (
    sales_agent         TEXT PRIMARY KEY,
    manager             TEXT,
    regional_office     TEXT
);

-- One row per sales opportunity (the main table)
CREATE TABLE sales_pipeline (
    opportunity_id      TEXT PRIMARY KEY,
    sales_agent         TEXT,
    product              TEXT,
    account              TEXT,
    deal_stage           TEXT,
    engage_date           DATE,
    close_date            DATE,
    close_value           REAL
);


-- Tracks every data quality problem found during cleaning.
-- One row per issue. Never deleted -- this is the audit trail.
DROP TABLE IF EXISTS data_quality_log;
CREATE TABLE data_quality_log (
    issue_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    opportunity_id  TEXT,
    issue_type      TEXT,
    issue_detail    TEXT,
    severity        TEXT
);