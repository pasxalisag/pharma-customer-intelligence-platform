SELECT
    EXTRACT(YEAR FROM o.order_date)::INTEGER AS year,
    ROUND(SUM(
        i.quantity * i.unit_list_price
        * (1 - i.discount_rate)
    ), 2) AS net_revenue
FROM pharma.orders o
JOIN pharma.order_items i
    ON o.order_id = i.order_id
WHERE o.order_status = 'Completed'
GROUP BY 1
ORDER BY 1;