"""
clean_data.py
--------------
Cleans and validates the data already loaded into the database.
Fixes known issues and logs everything it finds into data_quality_log.

IMPORTANT: run load_data.py first, then this script.

Run:
    python src/clean_data.py
"""

import os
import sqlite3

DB_PATH = os.path.join("data", "processed", "sales_ops.db")


def fix_sector_typo(cur):
    """
    Fix: 'technolgy' → 'technology' in the accounts table.
    This is a real typo in the source data.
    UPDATE changes existing rows. WHERE limits it to only the misspelled ones.
    """
    cur.execute("""
        UPDATE accounts
        SET sector = 'technology'
        WHERE sector = 'technolgy'
    """)
    rows_fixed = cur.rowcount  # rowcount tells you how many rows were just changed
    print(f"  Fixed sector typo in {rows_fixed} account(s): 'technolgy' → 'technology'")


def create_quality_log(cur):
    """
    Create a fresh data_quality_log table to record every problem we find.
    DROP + CREATE means this script is safe to re-run -- it starts clean each time.
    """
    cur.execute("DROP TABLE IF EXISTS data_quality_log")
    cur.execute("""
        CREATE TABLE data_quality_log (
            issue_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            opportunity_id  TEXT,
            issue_type      TEXT,
            issue_detail    TEXT,
            severity        TEXT
        )
    """)
    print("  Created data_quality_log table")


def flag_unlinked_deals(cur):
    """
    Flag deals where no account is linked.
    These are real open deals that can't be assigned to a territory or
    included in account-level forecasting. We log them; we don't delete them.
    """
    cur.execute("""
        INSERT INTO data_quality_log
            (opportunity_id, issue_type, issue_detail, severity)
        SELECT
            opportunity_id,
            'missing_account',
            'No account linked to this deal',
            'medium'
        FROM sales_pipeline
        WHERE account = '' OR account IS NULL
    """)
    print(f"  Flagged {cur.rowcount} deals with no account linked  [severity: medium]")


def flag_missing_close_dates(cur):
    """
    Flag Won deals with no close_date.
    A Won deal must have a close date for revenue reporting to work.
    """
    cur.execute("""
        INSERT INTO data_quality_log
            (opportunity_id, issue_type, issue_detail, severity)
        SELECT
            opportunity_id,
            'missing_close_date',
            'Deal is Won but has no close_date recorded',
            'high'
        FROM sales_pipeline
        WHERE deal_stage = 'Won'
          AND (close_date = '' OR close_date IS NULL)
    """)
    print(f"  Flagged {cur.rowcount} Won deals with missing close_date  [severity: high]")


def fix_empty_close_values(cur):
    """
    Set empty close_value to 0.
    Empty strings in a number column break SUM() and AVG() calculations.
    """
    cur.execute("""
        UPDATE sales_pipeline
        SET close_value = 0
        WHERE close_value = '' OR close_value IS NULL
    """)
    print(f"  Set {cur.rowcount} empty close_value fields to 0")


def print_summary(cur):
    """Print a summary of everything logged."""
    print()
    print("  --- Data Quality Log Summary ---")
    for row in cur.execute("""
        SELECT issue_type, severity, COUNT(*) AS count
        FROM data_quality_log
        GROUP BY issue_type, severity
        ORDER BY count DESC
    """):
        issue, severity, count = row
        print(f"  {issue:<25} severity: {severity:<8} count: {count}")

    total = cur.execute("SELECT COUNT(*) FROM data_quality_log").fetchone()[0]
    print(f"\n  Total issues logged: {total}")


def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    print("Running data cleaning...")
    fix_sector_typo(cur)
    create_quality_log(cur)
    flag_unlinked_deals(cur)
    flag_missing_close_dates(cur)
    fix_empty_close_values(cur)
    conn.commit()

    print_summary(cur)
    conn.close()
    print("\nCleaning complete.")


if __name__ == "__main__":
    main()