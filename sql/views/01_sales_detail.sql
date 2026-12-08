CREATE OR REPLACE VIEW pharma.vw_sales_detail AS
SELECT
    o.order_id,
    i.order_item_id,
    o.order_date,
    o.customer_id,
    o.sales_rep_id,
    i.product_id,
    i.quantity,
    i.unit_list_price,
    i.discount_rate,
    i.unit_cost,
    i.quantity * i.unit_list_price AS gross_sales,
    i.quantity * i.unit_list_price
        * i.discount_rate AS discount_amount,
    i.quantity * i.unit_list_price
        * (1 - i.discount_rate) AS net_sales,
    i.quantity * i.unit_cost AS cogs,
    i.quantity * (
        i.unit_list_price * (1 - i.discount_rate)
        - i.unit_cost
    ) AS gross_profit
FROM pharma.orders o
JOIN pharma.order_items i
    ON o.order_id = i.order_id
WHERE o.order_status = 'Completed';