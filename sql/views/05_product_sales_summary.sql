CREATE OR REPLACE VIEW pharma.vw_product_sales_summary AS
SELECT
    p.product_id,
    p.sku,
    p.product_name,
    p.category,
    p.price_tier,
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
JOIN pharma.products p
    ON s.product_id = p.product_id
GROUP BY
    p.product_id,
    p.sku,
    p.product_name,
    p.category,
    p.price_tier;