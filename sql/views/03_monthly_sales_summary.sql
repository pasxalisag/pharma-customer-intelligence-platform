CREATE OR REPLACE VIEW pharma.vw_monthly_sales_summary AS
SELECT
    DATE_TRUNC('month', order_date)::DATE AS month,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS purchasing_customers,
    SUM(quantity) AS total_units,
    SUM(gross_sales) AS gross_sales,
    SUM(discount_amount) AS discount_amount,
    SUM(net_sales) AS net_sales,
    SUM(cogs) AS cogs,
    SUM(gross_profit) AS gross_profit,
    ROUND(
        100 * SUM(gross_profit)
        / NULLIF(SUM(net_sales), 0), 4
    ) AS gross_margin_pct
FROM pharma.vw_sales_detail
GROUP BY 1;