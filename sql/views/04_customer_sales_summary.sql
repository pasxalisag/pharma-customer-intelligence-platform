CREATE OR REPLACE VIEW pharma.vw_customer_sales_summary AS
SELECT
    customer_id,
    MIN(order_date) AS first_order_date,
    MAX(order_date) AS last_order_date,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(quantity) AS total_units,
    SUM(net_sales) AS net_sales,
    SUM(cogs) AS cogs,
    SUM(gross_profit) AS gross_profit,
    ROUND(
        SUM(net_sales)
        / NULLIF(COUNT(DISTINCT order_id), 0), 2
    ) AS average_order_value
FROM pharma.vw_sales_detail
GROUP BY customer_id;