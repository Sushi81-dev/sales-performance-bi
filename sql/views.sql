-- Reporting views on top of the star schema.
-- Written in standard SQL: they run on SQLite, PostgreSQL and SQL Server
-- (on SQL Server, replace the || string join with CONCAT if needed).
-- Tableau and Power BI can connect to these views directly, or to the CSVs.

-- 1. One wide row per sales line, with every attribute a dashboard needs
DROP VIEW IF EXISTS vw_sales_enriched;
CREATE VIEW vw_sales_enriched AS
SELECT f.sales_line_id,
       f.invoice_no,
       f.doc_type,
       d.date,
       d.month_start,
       d.fiscal_year,
       d.fiscal_quarter,
       d.fiscal_month_no,
       d.is_quarter_end_push,
       p.product_line,
       p.model,
       c.customer_name,
       c.channel,
       g.zone,
       g.state,
       g.territory,
       r.rep_name,
       r.zonal_manager,
       f.quantity,
       f.gross_amount,
       f.discount_amount,
       f.net_sales,
       f.cost_amount,
       f.net_sales - f.cost_amount AS gross_margin
FROM fact_sales f
JOIN dim_date      d ON d.date_key     = f.date_key
JOIN dim_product   p ON p.product_key  = f.product_key
JOIN dim_customer  c ON c.customer_key = f.customer_key
JOIN dim_geography g ON g.territory_key = c.territory_key
JOIN dim_sales_rep r ON r.rep_key      = f.rep_key;

-- 2. Rep performance vs target, by month
DROP VIEW IF EXISTS vw_rep_monthly_vs_target;
CREATE VIEW vw_rep_monthly_vs_target AS
WITH actual AS (
    SELECT f.rep_key, d.month_start, SUM(f.net_sales) AS net_sales
    FROM fact_sales f
    JOIN dim_date d ON d.date_key = f.date_key
    GROUP BY f.rep_key, d.month_start
)
SELECT t.month_start,
       dm.fiscal_year,
       dm.fiscal_quarter,
       r.rep_key,
       r.rep_name,
       r.zone,
       r.zonal_manager,
       t.target_net_sales,
       COALESCE(a.net_sales, 0)                                   AS net_sales,
       ROUND(100.0 * COALESCE(a.net_sales, 0) / t.target_net_sales, 1) AS attainment_pct
FROM fact_targets t
JOIN dim_sales_rep r ON r.rep_key = t.rep_key
JOIN (SELECT DISTINCT month_start, fiscal_year, fiscal_quarter FROM dim_date) dm
     ON dm.month_start = t.month_start
LEFT JOIN actual a ON a.rep_key = t.rep_key AND a.month_start = t.month_start
WHERE t.month_start <= (SELECT MAX(d.month_start) FROM fact_sales f JOIN dim_date d ON d.date_key = f.date_key);

-- 3. Zone summary by financial year, with year-on-year growth
--    (FY26 only has April-December, so it is compared with April-December of FY25)
DROP VIEW IF EXISTS vw_zone_fy_summary;
CREATE VIEW vw_zone_fy_summary AS
WITH by_zone AS (
    SELECT d.fiscal_year,
           g.zone,
           SUM(f.net_sales)                                   AS net_sales,
           SUM(f.net_sales - f.cost_amount)                   AS gross_margin,
           SUM(CASE WHEN d.fiscal_month_no <= 9 THEN f.net_sales ELSE 0 END) AS net_sales_apr_dec
    FROM fact_sales f
    JOIN dim_date d      ON d.date_key = f.date_key
    JOIN dim_customer c  ON c.customer_key = f.customer_key
    JOIN dim_geography g ON g.territory_key = c.territory_key
    GROUP BY d.fiscal_year, g.zone
)
SELECT fiscal_year,
       zone,
       net_sales,
       ROUND(100.0 * gross_margin / net_sales, 1)             AS gross_margin_pct,
       net_sales_apr_dec,
       ROUND(100.0 * (net_sales_apr_dec - LAG(net_sales_apr_dec) OVER (PARTITION BY zone ORDER BY fiscal_year))
             / LAG(net_sales_apr_dec) OVER (PARTITION BY zone ORDER BY fiscal_year), 1) AS yoy_growth_apr_dec_pct
FROM by_zone;

-- 4. Product line mix and profitability by financial year
DROP VIEW IF EXISTS vw_product_line_fy;
CREATE VIEW vw_product_line_fy AS
SELECT d.fiscal_year,
       p.product_line,
       SUM(f.quantity)                                                   AS units,
       SUM(f.net_sales)                                                  AS net_sales,
       ROUND(100.0 * SUM(f.discount_amount) / SUM(f.gross_amount), 1)    AS discount_pct,
       ROUND(100.0 * SUM(f.net_sales - f.cost_amount) / SUM(f.net_sales), 1) AS gross_margin_pct,
       ROUND(100.0 * SUM(CASE WHEN f.doc_type = 'Credit Note' THEN -f.net_sales ELSE 0 END)
             / SUM(CASE WHEN f.doc_type = 'Invoice' THEN f.net_sales ELSE 0 END), 2) AS returns_pct
FROM fact_sales f
JOIN dim_date d    ON d.date_key = f.date_key
JOIN dim_product p ON p.product_key = f.product_key
GROUP BY d.fiscal_year, p.product_line;

-- 5. Customer concentration: rank customers by sales and show the running share
DROP VIEW IF EXISTS vw_customer_pareto;
CREATE VIEW vw_customer_pareto AS
WITH c AS (
    SELECT cu.customer_key, cu.customer_name, cu.channel, SUM(f.net_sales) AS net_sales
    FROM fact_sales f
    JOIN dim_customer cu ON cu.customer_key = f.customer_key
    GROUP BY cu.customer_key, cu.customer_name, cu.channel
)
SELECT customer_key,
       customer_name,
       channel,
       net_sales,
       RANK() OVER (ORDER BY net_sales DESC)                                        AS sales_rank,
       ROUND(100.0 * SUM(net_sales) OVER (ORDER BY net_sales DESC
                                          ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
             / SUM(net_sales) OVER (), 1)                                           AS cumulative_share_pct
FROM c;
