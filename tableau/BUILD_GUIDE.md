# Building the Tableau dashboard

About 60–90 minutes in **Tableau Public** (free) or Tableau Desktop. When you're done, publish to Tableau Public, add the link to the main README and put screenshots in `screenshots/`.

## 1. Connect to the data

1. **Connect → Text file** → open `data/fact_sales.csv`.
2. Drag the other files onto the canvas to create **relationships** (the "noodles", not joins):

| Table | Related to | Fields |
|---|---|---|
| `dim_date` | `fact_sales` | `date_key` = `date_key` |
| `dim_product` | `fact_sales` | `product_key` = `product_key` |
| `dim_customer` | `fact_sales` | `customer_key` = `customer_key` |
| `dim_sales_rep` | `fact_sales` | `rep_key` = `rep_key` |
| `dim_geography` | `dim_customer` | `territory_key` = `territory_key` |
| `fact_targets` | `dim_sales_rep` | `rep_key` = `rep_key` |

   Tableau's data model is a tree, so `fact_targets` can only hang off one table (`dim_sales_rep`). Dates on the target side are handled with a parameter, see below.

3. Check data types: `date`, `month_start`, `hire_date`, `exit_date` → **Date**; amounts → **Number (decimal)**.
4. Right-click `date` → **Default Properties → Fiscal Year Start → April**.

## 2. Create the calculated fields

Add every field from [`calculated_fields.md`](calculated_fields.md).

**Filtering sales and targets together:** create the parameter **Selected FY** and the two filter fields from the *Targets* section of `calculated_fields.md`, then put `FY Filter (sales)` and `FY Filter (targets)` on the Filters shelf (value = True) of every sheet that shows targets. For zones, use `zone` from `dim_sales_rep`: it filters both sales and targets.

## 3. Colours

Use the same pastel palette as the Power BI report:

| Use | Colour |
|---|---|
| Main series / on target | `#D9668F` (rose) |
| Second series / close to target | `#F7D774` (yellow) |
| Third series | `#F4A6C1` (pink) |
| Behind target | `#F8C8A0` (peach) |
| Extra categories | `#CDB4DB`, `#B8E0D2` |
| Dashboard background | `#FFF8EC` |

## 4. Build the sheets

| Sheet | Build |
|---|---|
| KPI cards | One sheet per KPI (`Net Sales (Cr)`, `Gross Margin %`, `Attainment %`, `YoY Growth % (FYTD)`), big number, no axes |
| Monthly trend | `MONTH(date)` on Columns (fiscal months), `SUM(net_sales)` on Rows, `fiscal_year` on Colour |
| Zone performance | `zone` on Rows, `SUM(net_sales)` and `Attainment %` as a dual-axis bar + circle |
| Map | `state` on Detail (set its geographic role to State/Province, country India), `SUM(net_sales)` on Colour |
| Rep leaderboard | `rep_name` on Rows, `Attainment %` as bars coloured by `Attainment Band`, `Gap to Target` as text |
| Product lines | `product_line` on Rows, `Gross Margin %` vs `Discount %` as a scatter, size = `SUM(net_sales)` |
| Channel mix | `channel` on Colour, `SUM(net_sales)` on Angle (pie) or as a 100% stacked bar by `fiscal_year` |
| Customer Pareto | `customer_name` on Columns sorted by sales, `SUM(net_sales)` bars + `Running Share of Sales` line (dual axis), reference line at 80% |

## 5. Assemble the dashboards

Follow [`../docs/dashboard_spec.md`](../docs/dashboard_spec.md): **Executive overview**, **Team vs target** and **Product & channel**. Add the **Selected FY** parameter control, plus `zone` (from `dim_sales_rep`) and `channel` filters, and set them to apply to all sheets that use this data source.

## 6. Check your numbers

With FY25 selected, `Net Sales`, `Gross Margin %` and `Attainment %` should match [`../reports/kpi_reference.md`](../reports/kpi_reference.md).

## 7. Publish

**File → Save to Tableau Public**. Copy the link into the README's *Live dashboards* section and save screenshots as `screenshots/tableau_overview.png`, `tableau_team.png` and `tableau_product.png`.
