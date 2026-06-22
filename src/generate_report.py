"""
generate_report.py
-------------------
Pulls data from the cleaned database, generates 4 charts using matplotlib,
and writes a single self-contained HTML report to reports/sales_report.html.

Run:
    python src/generate_report.py
Then open reports/sales_report.html in your browser.
"""

import base64
import io
import os
import sqlite3
from datetime import datetime

import matplotlib
matplotlib.use("Agg")  # stops matplotlib trying to open a window
import matplotlib.pyplot as plt

DB_PATH = os.path.join("data", "processed", "sales_ops.db")
REPORT_PATH = os.path.join("reports", "sales_report.html")


# ------------------------------------------------------------------
# HELPER: turn a matplotlib figure into a base64 string for HTML
# ------------------------------------------------------------------
def fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


# ------------------------------------------------------------------
# CHART 1: Number of deals in each stage
# ------------------------------------------------------------------
def chart_pipeline_by_stage(cur):
    rows = cur.execute("""
        SELECT deal_stage, COUNT(*) AS count
        FROM sales_pipeline
        GROUP BY deal_stage
        ORDER BY count DESC
    """).fetchall()

    labels = [r[0] for r in rows]
    values = [r[1] for r in rows]
    colors = ["#2ecc71", "#e74c3c", "#3498db", "#f39c12"]

    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(labels, values, color=colors)
    ax.set_title("Pipeline by Stage", fontsize=14, fontweight="bold")
    ax.set_ylabel("Number of Deals")
    # Add value labels on top of each bar
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 30,
                str(val), ha="center", fontsize=10)
    fig.tight_layout()
    return fig_to_base64(fig)


# ------------------------------------------------------------------
# CHART 2: Revenue by product (won deals only)
# ------------------------------------------------------------------
def chart_revenue_by_product(cur):
    rows = cur.execute("""
        SELECT product, SUM(close_value) AS revenue
        FROM sales_pipeline
        WHERE deal_stage = 'Won'
        GROUP BY product
        ORDER BY revenue DESC
    """).fetchall()

    labels = [r[0] for r in rows]
    values = [r[1] for r in rows]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(labels[::-1], values[::-1], color="#3498db")
    ax.set_title("Revenue by Product (Won Deals)", fontsize=14, fontweight="bold")
    ax.set_xlabel("Total Revenue ($)")
    # Format x-axis as dollars
    ax.xaxis.set_major_formatter(
        plt.FuncFormatter(lambda x, _: f"${x:,.0f}")
    )
    fig.tight_layout()
    return fig_to_base64(fig)


# ------------------------------------------------------------------
# CHART 3: Win rate by sector (joined to accounts table)
# ------------------------------------------------------------------
def chart_winrate_by_sector(cur):
    rows = cur.execute("""
        SELECT
            a.sector,
            ROUND(
                100.0 * SUM(CASE WHEN sp.deal_stage = 'Won' THEN 1 ELSE 0 END)
                / COUNT(*), 1
            ) AS win_rate
        FROM sales_pipeline sp
        JOIN accounts a ON sp.account = a.account
        GROUP BY a.sector
        ORDER BY win_rate DESC
    """).fetchall()

    labels = [r[0] for r in rows]
    values = [r[1] for r in rows]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(labels[::-1], values[::-1], color="#9b59b6")
    ax.set_title("Win Rate by Sector (%)", fontsize=14, fontweight="bold")
    ax.set_xlabel("Win Rate (%)")
    ax.set_xlim(0, 100)
    for i, val in enumerate(values[::-1]):
        ax.text(val + 0.5, i, f"{val}%", va="center", fontsize=9)
    fig.tight_layout()
    return fig_to_base64(fig)


# ------------------------------------------------------------------
# CHART 4: Top 10 agents by revenue
# ------------------------------------------------------------------
def chart_top_agents(cur):
    rows = cur.execute("""
        SELECT sales_agent, SUM(close_value) AS revenue
        FROM sales_pipeline
        WHERE deal_stage = 'Won'
        GROUP BY sales_agent
        ORDER BY revenue DESC
        LIMIT 10
    """).fetchall()

    labels = [r[0] for r in rows]
    values = [r[1] for r in rows]

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh(labels[::-1], values[::-1], color="#e67e22")
    ax.set_title("Top 10 Agents by Revenue", fontsize=14, fontweight="bold")
    ax.set_xlabel("Total Revenue ($)")
    ax.xaxis.set_major_formatter(
        plt.FuncFormatter(lambda x, _: f"${x:,.0f}")
    )
    fig.tight_layout()
    return fig_to_base64(fig)


# ------------------------------------------------------------------
# PULL KPI NUMBERS
# ------------------------------------------------------------------
def get_kpis(cur):
    total = cur.execute(
        "SELECT COUNT(*) FROM sales_pipeline"
    ).fetchone()[0]

    won = cur.execute(
        "SELECT COUNT(*) FROM sales_pipeline WHERE deal_stage = 'Won'"
    ).fetchone()[0]

    lost = cur.execute(
        "SELECT COUNT(*) FROM sales_pipeline WHERE deal_stage = 'Lost'"
    ).fetchone()[0]

    revenue = cur.execute(
        "SELECT SUM(close_value) FROM sales_pipeline WHERE deal_stage = 'Won'"
    ).fetchone()[0] or 0

    issues = cur.execute(
        "SELECT COUNT(*) FROM data_quality_log"
    ).fetchone()[0]

    win_rate = round(100 * won / (won + lost), 1) if (won + lost) > 0 else 0

    return {
        "total": total,
        "won": won,
        "lost": lost,
        "revenue": revenue,
        "win_rate": win_rate,
        "issues": issues,
    }


# ------------------------------------------------------------------
# BUILD THE HTML
# ------------------------------------------------------------------
def build_html(kpis, img1, img2, img3, img4):
    now = datetime.now().strftime("%d %b %Y, %H:%M")

    return f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>CRM Sales Report</title>
  <style>
    body {{
      font-family: -apple-system, Segoe UI, Arial, sans-serif;
      background: #f0f2f5;
      margin: 0;
      padding: 30px;
      color: #222;
    }}
    h1 {{ font-size: 24px; margin-bottom: 4px; }}
    .meta {{ color: #888; font-size: 13px; margin-bottom: 28px; }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 16px;
      margin-bottom: 28px;
    }}
    .kpi {{
      background: white;
      border-radius: 10px;
      padding: 20px;
      box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    }}
    .kpi .number {{
      font-size: 28px;
      font-weight: 700;
      color: #2c3e6b;
    }}
    .kpi .label {{
      font-size: 12px;
      color: #888;
      margin-top: 6px;
    }}
    .kpi.alert .number {{ color: #e74c3c; }}
    .chart-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
    }}
    .card {{
      background: white;
      border-radius: 10px;
      padding: 20px;
      box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    }}
    .card img {{ width: 100%; }}
    .quality-banner {{
      background: #fff8e1;
      border-left: 4px solid #f39c12;
      border-radius: 6px;
      padding: 14px 18px;
      margin-bottom: 24px;
      font-size: 14px;
    }}
  </style>
</head>
<body>

  <h1>CRM Sales Operations Report</h1>
  <div class="meta">Auto-generated: {now} &nbsp;|&nbsp; Source: data/processed/sales_ops.db</div>

  <div class="kpi-grid">
    <div class="kpi">
      <div class="number">{kpis['total']:,}</div>
      <div class="label">Total Opportunities</div>
    </div>
    <div class="kpi">
      <div class="number">${kpis['revenue']:,.0f}</div>
      <div class="label">Total Revenue (Won)</div>
    </div>
    <div class="kpi">
      <div class="number">{kpis['win_rate']}%</div>
      <div class="label">Win Rate</div>
    </div>
    <div class="kpi alert">
      <div class="number">{kpis['issues']:,}</div>
      <div class="label">Data Quality Issues Flagged</div>
    </div>
  </div>

  <div class="quality-banner">
    ⚠️ <strong>{kpis['issues']:,} deals</strong> are missing a linked account
    and cannot be included in territory or account-level reporting.
    See <code>data_quality_log</code> table for full details.
  </div>

  <div class="chart-grid">
    <div class="card"><img src="data:image/png;base64,{img1}"></div>
    <div class="card"><img src="data:image/png;base64,{img2}"></div>
    <div class="card"><img src="data:image/png;base64,{img3}"></div>
    <div class="card"><img src="data:image/png;base64,{img4}"></div>
  </div>

</body>
</html>"""


# ------------------------------------------------------------------
# MAIN
# ------------------------------------------------------------------
def main():
    os.makedirs("reports", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    print("Pulling data from database...")
    kpis = get_kpis(cur)
    print(f"  Total deals: {kpis['total']:,}")
    print(f"  Revenue:     ${kpis['revenue']:,.0f}")
    print(f"  Win rate:    {kpis['win_rate']}%")
    print(f"  Issues:      {kpis['issues']:,}")

    print("Generating charts...")
    img1 = chart_pipeline_by_stage(cur)
    img2 = chart_revenue_by_product(cur)
    img3 = chart_winrate_by_sector(cur)
    img4 = chart_top_agents(cur)
    print("  4 charts created")

    print("Building HTML report...")
    html = build_html(kpis, img1, img2, img3, img4)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\nDone. Open this file in your browser:")
    print(f"  {os.path.abspath(REPORT_PATH)}")


if __name__ == "__main__":
    main()