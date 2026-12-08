CREATE INDEX IF NOT EXISTS idx_customers_channel
    ON pharma.customers(channel_id);

CREATE INDEX IF NOT EXISTS idx_customers_sales_rep
    ON pharma.customers(sales_rep_id);

CREATE INDEX IF NOT EXISTS idx_orders_customer_date
    ON pharma.orders(customer_id, order_date);

CREATE INDEX IF NOT EXISTS idx_orders_sales_rep
    ON pharma.orders(sales_rep_id);

CREATE INDEX IF NOT EXISTS idx_orders_date
    ON pharma.orders(order_date);

CREATE INDEX IF NOT EXISTS idx_order_items_product
    ON pharma.order_items(product_id);