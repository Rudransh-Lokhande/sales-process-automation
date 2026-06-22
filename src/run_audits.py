"""
run_audits.py
--------------
Reads audit_queries.sql and runs each query against the database,
printing the results in a readable table format.

Run:
    python src/run_audits.py
"""

import os
import sqlite3

DB_PATH = os.path.join("data", "processed", "sales_ops.db")
SQL_PATH = os.path.join("sql", "audit_queries.sql")


def run_all_queries():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    with open(SQL_PATH) as f:
        raw = f.read()

    # Split the file into individual queries on blank lines between them
    blocks = raw.split("\n\n\n")

    for block in blocks:
        lines = block.strip().splitlines()
        # Pull the QUESTION comment as a label
        label = next((l.replace("--", "").strip()
                      for l in lines if l.strip().startswith("-- QUESTION")), "Query")
        # Pull only non-comment lines as the actual SQL
        sql = "\n".join(l for l in lines if not l.strip().startswith("--")).strip()
        if not sql:
            continue

        print(f"\n{'='*60}")
        print(label)
        print('='*60)

        cur.execute(sql)
        rows = cur.fetchall()
        headers = [d[0] for d in cur.description]

        # Print header row
        print("  " + "  |  ".join(f"{h:<28}" for h in headers))
        print("  " + "-" * (len(headers) * 33))

        for row in rows:
            print("  " + "  |  ".join(f"{str(v):<28}" for v in row))

        print(f"\n  → {len(rows)} row(s) returned")

    conn.close()


if __name__ == "__main__":
    run_all_queries()