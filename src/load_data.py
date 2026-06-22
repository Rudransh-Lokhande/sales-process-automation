"""
load_data.py
-------------
Reads the 4 CSV files in data/raw/ and loads them into a SQLite database
at data/processed/sales_ops.db, using the table structure defined in
sql/schema.sql.

Run:
    python src/load_data.py
"""

import csv
import os
import sqlite3

DB_PATH = os.path.join("data", "processed", "sales_ops.db")
SCHEMA_PATH = os.path.join("sql", "schema.sql")


def build_schema(conn):
    with open(SCHEMA_PATH) as f:
        conn.executescript(f.read())
    conn.commit()
    print("Schema created.")


def load_csv(conn, csv_path, table_name, columns):
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [tuple(row[col] for col in columns) for row in reader]

    placeholders = ",".join("?" for _ in columns)
    col_names = ",".join(columns)
    conn.executemany(
        f"INSERT INTO {table_name} ({col_names}) VALUES ({placeholders})",
        rows,
    )
    conn.commit()
    print(f"  Loaded {len(rows)} rows into '{table_name}'")


def main():
    os.makedirs("data/processed", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)

    build_schema(conn)

    load_csv(conn, "data/raw/accounts.csv", "accounts",
              ["account", "sector", "year_established", "revenue", "employees",
               "office_location", "subsidiary_of"])

    load_csv(conn, "data/raw/products.csv", "products",
              ["product", "series", "sales_price"])

    load_csv(conn, "data/raw/sales_teams.csv", "sales_teams",
              ["sales_agent", "manager", "regional_office"])

    load_csv(conn, "data/raw/sales_pipeline.csv", "sales_pipeline",
              ["opportunity_id", "sales_agent", "product", "account",
               "deal_stage", "engage_date", "close_date", "close_value"])

    conn.close()
    print(f"Done. Database created at {DB_PATH}")


if __name__ == "__main__":
    main()