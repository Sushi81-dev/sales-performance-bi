# KPI reference

Numbers calculated straight from the data with SQL (`sql/views.sql`).
Your dashboards should show the same values; if a card or chart differs,
check the measure or calculated field behind it.

Financial year = April to March. FY26 covers April–December 2025 only.

## Company totals by financial year

| fiscal_year   | net_sales   | gross_margin   |   gross_margin_pct |   invoices |   units | apr_dec   |   yoy_apr_dec_pct |
|:--------------|:------------|:---------------|-------------------:|-----------:|--------:|:----------|------------------:|
| FY24          | ₹460.3 Cr   | ₹87.1 Cr       |               18.9 |      14719 |  180428 | ₹348.4 Cr |             nan   |
| FY25          | ₹509.5 Cr   | ₹96.4 Cr       |               18.9 |      16064 |  198451 | ₹378.5 Cr |               8.6 |
| FY26          | ₹434.5 Cr   | ₹82.6 Cr       |               19   |      14022 |  169421 | ₹434.5 Cr |              14.8 |

`yoy_apr_dec_pct` compares April–December with April–December of the year before, so FY26 can be compared fairly.

## Target attainment

| fiscal_year   | net_sales   | target    |   attainment_pct |
|:--------------|:------------|:----------|-----------------:|
| FY24          | ₹460.3 Cr   | ₹488.3 Cr |             94.2 |
| FY25          | ₹509.5 Cr   | ₹548.7 Cr |             92.9 |
| FY26          | ₹434.5 Cr   | ₹439.6 Cr |             98.8 |

## Zones

| fiscal_year   | zone   | net_sales   |   gross_margin_pct | net_sales_apr_dec   |   yoy_growth_apr_dec_pct |   attainment_pct |
|:--------------|:-------|:------------|-------------------:|:--------------------|-------------------------:|-----------------:|
| FY24          | East   | ₹66.8 Cr    |               19.8 | ₹51.5 Cr            |                    nan   |             95.7 |
| FY24          | North  | ₹140.0 Cr   |               18.8 | ₹103.7 Cr           |                    nan   |             92.7 |
| FY24          | South  | ₹115.3 Cr   |               19.2 | ₹84.7 Cr            |                    nan   |             91.2 |
| FY24          | West   | ₹138.2 Cr   |               18.5 | ₹108.5 Cr           |                    nan   |             97.9 |
| FY25          | East   | ₹69.3 Cr    |               19.9 | ₹53.3 Cr            |                      3.4 |             88.4 |
| FY25          | North  | ₹162.6 Cr   |               18.7 | ₹121.8 Cr           |                     17.5 |             96.6 |
| FY25          | South  | ₹124.0 Cr   |               19.3 | ₹89.8 Cr            |                      6   |             93.2 |
| FY25          | West   | ₹153.7 Cr   |               18.4 | ₹113.5 Cr           |                      4.7 |             91   |
| FY26          | East   | ₹59.6 Cr    |               20   | ₹59.6 Cr            |                     11.9 |             94.3 |
| FY26          | North  | ₹136.8 Cr   |               18.7 | ₹136.8 Cr           |                     12.2 |             98.7 |
| FY26          | South  | ₹107.0 Cr   |               19.3 | ₹107.0 Cr           |                     19.1 |            105.5 |
| FY26          | West   | ₹131.2 Cr   |               18.6 | ₹131.2 Cr           |                     15.5 |             96.2 |

## Sales reps, FY26 to date (reps with 3+ months)

| rep_name          | zone   | net_sales   | target   |   attainment_pct |   months_on_target |   months |
|:------------------|:-------|:------------|:---------|-----------------:|-------------------:|---------:|
| Aarav Das         | South  | ₹27.6 Cr    | ₹21.2 Cr |            130.5 |                  5 |        9 |
| Ishaan Khan       | West   | ₹12.6 Cr    | ₹10.3 Cr |            122.2 |                  8 |        9 |
| Tarun Reddy       | South  | ₹17.9 Cr    | ₹15.5 Cr |            115.4 |                  6 |        9 |
| Imran Mishra      | East   | ₹11.7 Cr    | ₹10.9 Cr |            107.6 |                  6 |        9 |
| Rahul Joshi       | South  | ₹18.7 Cr    | ₹17.6 Cr |            106.6 |                  6 |        9 |
| Lakshmi Rao       | East   | ₹13.5 Cr    | ₹12.8 Cr |            105.5 |                  5 |        9 |
| Shreya Desai      | East   | ₹12.6 Cr    | ₹12.0 Cr |            104.9 |                  5 |        9 |
| Aditi Menon       | North  | ₹35.9 Cr    | ₹34.3 Cr |            104.6 |                  6 |        9 |
| Gurpreet Joshi    | North  | ₹27.4 Cr    | ₹26.8 Cr |            102.1 |                  4 |        9 |
| Pranav Mishra     | South  | ₹22.8 Cr    | ₹22.6 Cr |            101   |                  5 |        9 |
| Farhan Chatterjee | West   | ₹25.2 Cr    | ₹25.1 Cr |            100.7 |                  4 |        9 |
| Gurpreet Desai    | West   | ₹35.9 Cr    | ₹36.1 Cr |             99.5 |                  5 |        9 |
| Neha Pillai       | East   | ₹10.1 Cr    | ₹10.2 Cr |             99.4 |                  3 |        9 |
| Rahul Desai       | North  | ₹23.9 Cr    | ₹24.2 Cr |             98.8 |                  3 |        9 |
| Manoj Patel       | North  | ₹25.9 Cr    | ₹26.8 Cr |             96.8 |                  5 |        9 |
| Joseph Iyer       | West   | ₹39.3 Cr    | ₹43.3 Cr |             90.8 |                  3 |        9 |
| Varun Chatterjee  | North  | ₹23.6 Cr    | ₹26.5 Cr |             89.2 |                  2 |        9 |
| Pranav Menon      | West   | ₹18.1 Cr    | ₹21.7 Cr |             83.6 |                  3 |        9 |
| Suresh Sharma     | South  | ₹19.9 Cr    | ₹24.5 Cr |             81.1 |                  2 |        9 |
| Gurpreet Banerjee | East   | ₹11.7 Cr    | ₹17.4 Cr |             67.4 |                  2 |        9 |

## Product lines, FY25

| fiscal_year   | product_line       |   units | net_sales   |   discount_pct |   gross_margin_pct |   returns_pct |
|:--------------|:-------------------|--------:|:------------|---------------:|-------------------:|--------------:|
| FY25          | Televisions        |   35768 | ₹153.7 Cr   |           10.3 |               14.9 |          1.88 |
| FY25          | Refrigerators      |   27163 | ₹113.4 Cr   |           10.2 |               17.5 |          1.94 |
| FY25          | Air Conditioners   |   27410 | ₹111.8 Cr   |           10.3 |               18.3 |          1.34 |
| FY25          | Washing Machines   |   25133 | ₹62.6 Cr    |           10.3 |               20.2 |          1.89 |
| FY25          | Kitchen Appliances |   51479 | ₹36.8 Cr    |           10.3 |               28.2 |          1.66 |
| FY25          | Audio              |   31498 | ₹31.2 Cr    |           10.5 |               32.7 |          2.01 |

## Channels, all years

| channel       | net_sales   |   discount_pct |   gross_margin_pct |   share_pct |
|:--------------|:------------|---------------:|-------------------:|------------:|
| General Trade | ₹434.1 Cr   |            6.4 |               22.3 |        30.9 |
| Modern Trade  | ₹421.8 Cr   |           11.4 |               18   |        30   |
| E-commerce    | ₹400.3 Cr   |           13.4 |               16.1 |        28.5 |
| Institutional | ₹148.2 Cr   |            9.4 |               19.7 |        10.6 |

**Customer concentration:** the top 10% of customers bring **51.5%** of net sales.

## Quarter-end push

| is_quarter_end_push     |   discount_pct | net_sales_per_day   |
|:------------------------|---------------:|:--------------------|
| Other days              |           9.89 | ₹1.6 Cr             |
| Last 10 days of quarter |          12.38 | ₹2.5 Cr             |
