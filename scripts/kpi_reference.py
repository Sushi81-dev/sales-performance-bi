"""
Loads the CSVs into an in-memory SQLite database, runs the reporting views
and writes reports/kpi_reference.md: the numbers your Power BI and Tableau
dashboards should show. Use it to check that every measure and calculated
field is correct.

Run:  python scripts/kpi_reference.py
"""

from pathlib import Path
import sqlite3

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "reports"
OUT.mkdir(exist_ok=True)

con = sqlite3.connect(":memory:")
for csv in DATA.glob("*.csv"):
    pd.read_csv(csv).to_sql(csv.stem, con, index=False)
con.executescript((ROOT / "sql" / "views.sql").read_text())
q = lambda sql: pd.read_sql(sql, con)


def crore(x: float) -> str:
    return f"₹{x / 1e7:,.1f} Cr"


def table(df: pd.DataFrame) -> str:
    return df.to_markdown(index=False)


fy = q("""
    SELECT fiscal_year,
           SUM(net_sales) AS net_sales,
           SUM(gross_margin) AS gross_margin,
           SUM(CASE WHEN fiscal_month_no <= 9 THEN net_sales ELSE 0 END) AS apr_dec,
           COUNT(DISTINCT CASE WHEN doc_type = 'Invoice' THEN invoice_no END) AS invoices,
           SUM(quantity) AS units
    FROM vw_sales_enriched GROUP BY fiscal_year ORDER BY fiscal_year""")
fy["gross_margin_pct"] = (100 * fy.gross_margin / fy.net_sales).round(1)
fy["yoy_apr_dec_pct"] = (100 * fy.apr_dec.pct_change()).round(1)

# Attainment = all net sales / all targets, for months that have sales data.
# (This is what a simple "Net Sales / Target" measure shows in Power BI or Tableau.)
att = q("""
    WITH t AS (SELECT dm.fiscal_year, SUM(target_net_sales) AS target
               FROM fact_targets ft
               JOIN (SELECT DISTINCT month_start, fiscal_year FROM dim_date) dm ON dm.month_start = ft.month_start
               WHERE ft.month_start <= (SELECT MAX(month_start) FROM vw_sales_enriched)
               GROUP BY dm.fiscal_year),
         s AS (SELECT fiscal_year, SUM(net_sales) AS net_sales FROM vw_sales_enriched GROUP BY fiscal_year)
    SELECT s.fiscal_year, s.net_sales, t.target FROM s JOIN t USING (fiscal_year) ORDER BY s.fiscal_year""")
att["attainment_pct"] = (100 * att.net_sales / att.target).round(1)

zone = q("SELECT * FROM vw_zone_fy_summary ORDER BY fiscal_year, zone")
zone_att = q("""
    WITH t AS (SELECT dm.fiscal_year, r.zone, SUM(target_net_sales) AS target
               FROM fact_targets ft
               JOIN dim_sales_rep r ON r.rep_key = ft.rep_key
               JOIN (SELECT DISTINCT month_start, fiscal_year FROM dim_date) dm ON dm.month_start = ft.month_start
               WHERE ft.month_start <= (SELECT MAX(month_start) FROM vw_sales_enriched)
               GROUP BY dm.fiscal_year, r.zone)
    SELECT z.fiscal_year, z.zone, ROUND(100.0 * z.net_sales / t.target, 1) AS attainment_pct
    FROM vw_zone_fy_summary z JOIN t ON t.fiscal_year = z.fiscal_year AND t.zone = z.zone""")
zone = zone.merge(zone_att, on=["fiscal_year", "zone"])

reps = q("""
    SELECT rep_name, zone, SUM(net_sales) AS net_sales, SUM(target_net_sales) AS target,
           ROUND(100.0 * SUM(net_sales) / SUM(target_net_sales), 1) AS attainment_pct,
           SUM(attainment_pct >= 100) AS months_on_target, COUNT(*) AS months
    FROM vw_rep_monthly_vs_target WHERE fiscal_year = 'FY26'
    GROUP BY rep_key, rep_name, zone HAVING COUNT(*) >= 3 ORDER BY attainment_pct DESC""")

lines = q("SELECT * FROM vw_product_line_fy WHERE fiscal_year = 'FY25' ORDER BY net_sales DESC")
channel = q("""
    SELECT channel, SUM(net_sales) AS net_sales,
           ROUND(100.0 * SUM(discount_amount) / SUM(gross_amount), 1) AS discount_pct,
           ROUND(100.0 * SUM(gross_margin) / SUM(net_sales), 1) AS gross_margin_pct
    FROM vw_sales_enriched GROUP BY channel ORDER BY net_sales DESC""")
channel["share_pct"] = (100 * channel.net_sales / channel.net_sales.sum()).round(1)
pareto = q("SELECT * FROM vw_customer_pareto")
top10 = pareto.head(len(pareto) // 10).net_sales.sum() / pareto.net_sales.sum() * 100
push = q("""
    SELECT is_quarter_end_push, ROUND(100.0 * SUM(discount_amount) / SUM(gross_amount), 2) AS discount_pct,
           SUM(net_sales) * 1.0 / COUNT(DISTINCT date) AS net_sales_per_day
    FROM vw_sales_enriched WHERE doc_type = 'Invoice' GROUP BY is_quarter_end_push""")

for df, cols in [(fy, ["net_sales", "gross_margin", "apr_dec"]), (att, ["net_sales", "target"]),
                 (zone, ["net_sales", "net_sales_apr_dec"]), (reps, ["net_sales", "target"]),
                 (lines, ["net_sales"]), (channel, ["net_sales"])]:
    for c in cols:
        df[c] = df[c].map(crore)
push["net_sales_per_day"] = push.net_sales_per_day.map(crore)
push["is_quarter_end_push"] = push.is_quarter_end_push.map({0: "Other days", 1: "Last 10 days of quarter"})

md = f"""# KPI reference

Numbers calculated straight from the data with SQL (`sql/views.sql`).
Your dashboards should show the same values; if a card or chart differs,
check the measure or calculated field behind it.

Financial year = April to March. FY26 covers April–December 2025 only.

## Company totals by financial year

{table(fy[["fiscal_year", "net_sales", "gross_margin", "gross_margin_pct", "invoices", "units", "apr_dec", "yoy_apr_dec_pct"]])}

`yoy_apr_dec_pct` compares April–December with April–December of the year before, so FY26 can be compared fairly.

## Target attainment

{table(att)}

## Zones

{table(zone)}

## Sales reps, FY26 to date (reps with 3+ months)

{table(reps)}

## Product lines, FY25

{table(lines)}

## Channels, all years

{table(channel)}

**Customer concentration:** the top 10% of customers bring **{top10:.1f}%** of net sales.

## Quarter-end push

{table(push)}
"""
(OUT / "kpi_reference.md").write_text(md, encoding="utf-8")
print(f"Wrote {OUT / 'kpi_reference.md'}")
