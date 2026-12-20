# Sales Performance BI

**Power BI · Tableau · SQL · Python** — a complete business-intelligence kit for the field sales team of a consumer-appliance brand selling to retailers across India: star-schema data, SQL reporting views, DAX measures, Tableau calculated fields, a dashboard design and a KPI reference to check every number against.

Period: **April 2023 – December 2025** (financial years FY24, FY25 and FY26 to date; April–March).

---

## Business questions

1. Are we on track for the year, and which zones and reps are behind target?
2. Are we growing profitably, or buying sales with discounts?
3. How much do we depend on a few large customers and on the quarter-end push?

## Key insights

| | Insight |
|---|---|
| 📈 | **FY26 is the strongest year so far:** April–December net sales are **₹434.5 Cr, up 14.8%** on the same months of FY25 (FY25 grew 8.6%). |
| 🎯 | **Target attainment improved from 92.9% (FY25) to 98.8% (FY26 to date).** South is ahead of plan at 105.5%; East is the smallest zone and was the furthest behind in FY25 (88.4%). |
| 📺 | **Televisions bring 30% of sales but the lowest margin (14.9%).** Kitchen appliances and audio are only 13% of sales but earn 28–33% margin. |
| 🏪 | **General trade dealers are the most profitable channel** (6.4% discount, 22.3% margin); e-commerce needs the deepest discounts (13.4%) and earns the least (16.1%). |
| 🧾 | **The top 10% of customers bring 51.5% of net sales.** Losing one large account would hurt a whole territory. |
| ⏱️ | **The last 10 days of each quarter bring ₹2.5 Cr a day vs ₹1.6 Cr on other days**, but at a higher discount (12.4% vs 9.9%). |

All numbers come from [`reports/kpi_reference.md`](reports/kpi_reference.md), which is calculated with SQL straight from the data.

## Dashboards

Three report pages, designed in [`docs/dashboard_spec.md`](docs/dashboard_spec.md):

| Page | What it shows |
|---|---|
| **Executive overview** | Net sales, YoY growth, target attainment, margin; monthly trend vs last year; zones; product mix; state map |
| **Team vs target** | Rep leaderboard with attainment bands, zone × month heatmap, quarter-end push |
| **Product & channel** | Margin vs discount by product line, channel mix, customer Pareto |

The report is built twice, once in **Power BI** and once in **Tableau**, from the same data and with the same pastel theme.

- Power BI: [`powerbi/BUILD_GUIDE.md`](powerbi/BUILD_GUIDE.md), [`measures.dax`](powerbi/measures.dax), [`pastel_theme.json`](powerbi/pastel_theme.json)
- Tableau: [`tableau/BUILD_GUIDE.md`](tableau/BUILD_GUIDE.md), [`calculated_fields.md`](tableau/calculated_fields.md)

*Screenshots and the Tableau Public link will be added in [`screenshots/`](screenshots/).*

## Data model

A star schema, ready for Power BI or Tableau:

```
                     dim_date
                        │
 dim_product ──── fact_sales ──── dim_customer ──── dim_geography
                        │                                 │
                  dim_sales_rep ──── fact_targets ────────┘
```

| Table | Rows | Description |
|---|---|---|
| `fact_sales` | 75,124 | invoice and credit-note lines: quantity, gross amount, discount, net sales, cost |
| `fact_targets` | 720 | monthly net-sales target per territory and rep (to March 2026) |
| `dim_date` | 1,096 | calendar with financial year, fiscal quarter and month, quarter-end flag |
| `dim_product` | 52 | SKU, product line, model, list price, unit cost |
| `dim_customer` | 543 | retailer, channel (Modern Trade, General Trade, E-commerce, Institutional), credit days |
| `dim_sales_rep` | 26 | rep, zone, zonal manager, hire and exit dates |
| `dim_geography` | 20 | territory (city), state, zone |

### About the data

The data is **simulated**, because real company sales data can't be shared publicly. It is built to behave like real B2B sales data:

- **seasonality by product:** ACs and refrigerators peak March–May, TVs and kitchen appliances in the festive season, washing machines around the monsoon
- **quarter-end push:** more invoices, at deeper discounts, in the last 10 days of each quarter
- **people effects:** reps differ in skill, new reps take about six months to ramp up, some reps leave and territories sit vacant for a few weeks
- **targets** are planned from last year's sales plus growth, so some territories beat them and others miss
- **returns** appear as credit notes (negative rows) a few weeks after the invoice
- **customer concentration:** large modern-trade and e-commerce accounts next to many small dealers

## SQL

[`sql/views.sql`](sql/views.sql) has five reporting views (standard SQL: SQLite, PostgreSQL, SQL Server):

| View | Purpose |
|---|---|
| `vw_sales_enriched` | one wide row per sales line with every dashboard attribute |
| `vw_rep_monthly_vs_target` | actual vs target by rep and month, attainment % |
| `vw_zone_fy_summary` | zone results by financial year, margin %, like-for-like YoY growth (`LAG`) |
| `vw_product_line_fy` | units, sales, discount %, margin % and returns % by product line |
| `vw_customer_pareto` | customer ranking and running share of sales (`RANK`, windowed `SUM`) |

## Run it yourself

```bash
git clone https://github.com/Sushi81-dev/sales-performance-bi.git
cd sales-performance-bi
pip install -r requirements.txt

python data/generate_data.py      # writes the seven CSVs to data/
python scripts/kpi_reference.py   # writes reports/kpi_reference.md
```

GitHub Actions runs both steps automatically whenever the code changes ([`.github/workflows/build.yml`](.github/workflows/build.yml)).

## Repository structure

```
├── data/                  # generate_data.py + star-schema CSVs
├── sql/views.sql          # reporting views
├── scripts/kpi_reference.py
├── reports/kpi_reference.md
├── powerbi/               # DAX measures, theme, build guide
├── tableau/               # calculated fields, build guide
├── docs/dashboard_spec.md # page layouts and the story each page tells
└── screenshots/
```

## Author

**Susmita Mukherjee** · Data & analytics · [GitHub](https://github.com/Sushi81-dev)
