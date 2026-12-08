CREATE OR REPLACE VIEW pharma.vw_sales_rep_summary AS
SELECT
    r.sales_rep_id,
    r.rep_code,
    r.first_name,
    r.last_name,
    r.sales_role,
    r.territory,
    COUNT(DISTINCT s.order_id) AS total_orders,
    COUNT(DISTINCT s.customer_id) AS purchasing_customers,
    SUM(s.quantity) AS total_units,
    SUM(s.net_sales) AS net_sales,
    SUM(s.cogs) AS cogs,
    SUM(s.gross_profit) AS gross_profit,
    ROUND(
        100 * SUM(s.gross_profit)
        / NULLIF(SUM(s.net_sales), 0), 4
    ) AS gross_margin_pct
FROM pharma.vw_sales_detail s
JOIN pharma.sales_reps r
    ON s.sales_rep_id = r.sales_rep_id
GROUP BY
    r.sales_rep_id,
    r.rep_code,
    r.first_name,
    r.last_name,
    r.sales_role,
    r.territory;