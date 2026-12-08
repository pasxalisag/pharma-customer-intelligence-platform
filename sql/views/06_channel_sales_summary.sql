CREATE OR REPLACE VIEW pharma.vw_channel_sales_summary AS
SELECT
    ch.channel_id,
    ch.channel_name,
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
JOIN pharma.customers c
    ON s.customer_id = c.customer_id
JOIN pharma.channels ch
    ON c.channel_id = ch.channel_id
GROUP BY ch.channel_id, ch.channel_name;