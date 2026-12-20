# Building the Power BI report

About 60–90 minutes in **Power BI Desktop** (free, Windows). When you're done, save the report as `powerbi/Sales_Performance.pbix` and add screenshots to `screenshots/`.

## 1. Load the data

1. **Home → Get data → Text/CSV** and load all seven files from `data/`:
   `dim_date`, `dim_product`, `dim_geography`, `dim_sales_rep`, `dim_customer`, `fact_sales`, `fact_targets`.
2. In **Power Query**, check the column types:
   - `dim_date[date]`, `dim_date[month_start]`, `fact_targets[month_start]`, `dim_sales_rep[hire_date]`, `dim_sales_rep[exit_date]` → **Date**
   - `date_key` columns → **Whole number**
   - amounts (`gross_amount`, `discount_amount`, `net_sales`, `cost_amount`, `target_net_sales`) → **Fixed decimal number**
3. **Close & Apply**.

## 2. Build the model (star schema)

Open **Model view** and create these relationships (all *many-to-one*, single direction):

| From (many) | To (one) |
|---|---|
| `fact_sales[date_key]` | `dim_date[date_key]` |
| `fact_sales[product_key]` | `dim_product[product_key]` |
| `fact_sales[customer_key]` | `dim_customer[customer_key]` |
| `fact_sales[rep_key]` | `dim_sales_rep[rep_key]` |
| `dim_customer[territory_key]` | `dim_geography[territory_key]` |
| `fact_targets[month_start]` | `dim_date[date]` |
| `fact_targets[rep_key]` | `dim_sales_rep[rep_key]` |
| `fact_targets[territory_key]` | `dim_geography[territory_key]` |

Then:

- Select `dim_date` → **Table tools → Mark as date table** → column `date`.
- Sort `dim_date[month_name]` by `fiscal_month_no` (**Column tools → Sort by column**), so months run April → March.
- Hide the key columns (`*_key`) in report view so slicers only show readable names.
- Use `dim_geography` for zone/state/territory slicers and `dim_sales_rep` for rep slicers.

## 3. Add the measures

1. **Home → Enter data**, name the table `_Measures`, load it, then delete its column.
2. Add every measure from [`measures.dax`](measures.dax) (**New measure**, paste one at a time).
3. Format: `Net Sales`, `Gross Margin`, `Target`, `Gap to Target` → Currency (₹), no decimals; all `%` measures → Percentage, 1 decimal.

## 4. Apply the theme

**View → Themes → Browse for themes** → [`pastel_theme.json`](pastel_theme.json).

## 5. Build the pages

Follow the layout in [`../docs/dashboard_spec.md`](../docs/dashboard_spec.md):

1. **Executive overview:** KPI cards, monthly trend vs last year, zone map or bar, product-line donut.
2. **Team vs target:** rep table with attainment colour, attainment by month, zone matrix.
3. **Product & channel:** margin vs discount by product line, channel mix, customer Pareto.

Add slicers for **fiscal year**, **zone** and **channel** on every page (**View → Sync slicers**).

## 6. Check your numbers

Compare your cards and tables with [`../reports/kpi_reference.md`](../reports/kpi_reference.md). For example, with FY25 selected, **Net Sales** and **Target Attainment %** should match the values listed there exactly.

## 7. Publish

- Save as `powerbi/Sales_Performance.pbix`.
- Optional: **Publish to Power BI service** and use **File → Embed report → Publish to web** for a public link (this needs a work account).
- Take screenshots of each page and put them in `screenshots/` (`powerbi_overview.png`, `powerbi_team.png`, `powerbi_product.png`).
