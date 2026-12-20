# Tableau calculated fields

Create these in **Analysis → Create Calculated Field**. Names in `[brackets]` are fields from the data or other calculations below.

## Sales

| Name | Formula |
|---|---|
| Net Sales | `SUM([net_sales])` |
| Gross Margin | `SUM([net_sales]) - SUM([cost_amount])` |
| Gross Margin % | `[Gross Margin] / SUM([net_sales])` |
| Discount % | `SUM([discount_amount]) / SUM([gross_amount])` |
| Invoices | `COUNTD(IF [doc_type] = "Invoice" THEN [invoice_no] END)` |
| Avg Invoice Value | `SUM(IF [doc_type] = "Invoice" THEN [net_sales] END) / [Invoices]` |
| Returns % | `-SUM(IF [doc_type] = "Credit Note" THEN [net_sales] END) / SUM(IF [doc_type] = "Invoice" THEN [net_sales] END)` |
| Net Sales (Cr) | `SUM([net_sales]) / 10000000` — format as number, 1 decimal, prefix "₹", suffix " Cr" |

## Dates and time comparison

Set the financial year once: right-click the `date` field → **Default Properties → Fiscal Year Start → April**.

| Name | Formula |
|---|---|
| Last Sales Date | `{ FIXED : MAX(DATEPARSE("yyyyMMdd", STR([date_key (fact_sales)]))) }` — the last day with sales (31 Dec 2025). It reads the date from `fact_sales`, because `dim_date` runs on to March 2026. |
| Net Sales Current FY | `SUM(IF [fiscal_year] = "FY26" THEN [net_sales] END)` |
| Net Sales Prior FY Same Months | `SUM(IF [fiscal_year] = "FY25" AND [fiscal_month_no] <= 9 THEN [net_sales] END)` |
| YoY Growth % (FYTD) | `([Net Sales Current FY] - [Net Sales Prior FY Same Months]) / [Net Sales Prior FY Same Months]` |

For a dynamic version, add a parameter **Selected FY** (string list: FY24, FY25, FY26) and replace `"FY26"` / `"FY25"` with the parameter and its previous year:

```
// Prior FY label for the parameter
"FY" + STR(INT(MID([Selected FY], 3, 2)) - 1)
```

In a monthly line chart you can also use a table calculation: **Quick Table Calculation → Year over Year Growth**.

## Targets

`fact_targets` is related to `dim_sales_rep` (rep_key). To filter sales and targets by the same financial year, create a string parameter **Selected FY** (list: FY24, FY25, FY26; default FY25) and the fields below.

| Name | Formula |
|---|---|
| Target FY | `"FY" + RIGHT(STR(YEAR(DATEADD('month', 9, [month_start (fact_targets)]))), 2)` — April 2024 → FY25 |
| FY Filter (sales) | `[fiscal_year] = [Selected FY]` |
| FY Filter (targets) | `[Target FY] = [Selected FY]` |
| Target (to date) | `SUM(IF [month_start (fact_targets)] <= [Last Sales Date] THEN [target_net_sales] END)` |
| Attainment % | `SUM([net_sales]) / [Target (to date)]` |
| Gap to Target | `SUM([net_sales]) - [Target (to date)]` |
| Attainment Band | `IF [Attainment %] >= 1 THEN "On target" ELSEIF [Attainment %] >= 0.9 THEN "Close (90–99%)" ELSE "Behind (<90%)" END` |

Colour the bands: On target `#D9668F`, Close `#F7D774`, Behind `#F8C8A0`.

## Customers

| Name | Formula |
|---|---|
| Customer Rank | `RANK(SUM([net_sales]), 'desc')` — table calculation, compute using `customer_name` |
| Running Share of Sales | `RUNNING_SUM(SUM([net_sales])) / TOTAL(SUM([net_sales]))` — compute using `customer_name`, sorted by net sales descending |
| Top 10% Customer | `[Customer Rank] <= WINDOW_COUNT(SUM([net_sales])) * 0.1` |

## Quarter-end push

| Name | Formula |
|---|---|
| Period Type | `IF [is_quarter_end_push] = 1 THEN "Last 10 days of quarter" ELSE "Other days" END` |
| Net Sales per Day | `SUM([net_sales]) / COUNTD([date])` |
