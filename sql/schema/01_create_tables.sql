CREATE TABLE IF NOT EXISTS pharma.channels (
    channel_id SMALLINT PRIMARY KEY,
    channel_name VARCHAR(50) NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS pharma.sales_reps (
    sales_rep_id INTEGER PRIMARY KEY,
    rep_code VARCHAR(10) NOT NULL UNIQUE,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    sales_role VARCHAR(30) NOT NULL,
    territory VARCHAR(100) NOT NULL,
    hire_date DATE NOT NULL,
    is_active BOOLEAN NOT NULL
);
CREATE TABLE IF NOT EXISTS pharma.products (
    product_id INTEGER PRIMARY KEY,
    sku VARCHAR(20) NOT NULL UNIQUE,
    product_name VARCHAR(150) NOT NULL,
    category VARCHAR(80) NOT NULL,
    price_tier VARCHAR(20) NOT NULL,
    list_price NUMERIC(10,2) NOT NULL CHECK (list_price > 0),
    unit_cost NUMERIC(10,2) NOT NULL CHECK (unit_cost >= 0),
    launch_date DATE NOT NULL,
    is_active BOOLEAN NOT NULL
);
CREATE TABLE IF NOT EXISTS pharma.customers (
    customer_id INTEGER PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    channel_id SMALLINT NOT NULL
        REFERENCES pharma.channels(channel_id),
    sales_rep_id INTEGER NOT NULL
        REFERENCES pharma.sales_reps(sales_rep_id),
    region VARCHAR(50) NOT NULL,
    city VARCHAR(80) NOT NULL,
    postal_code VARCHAR(10) NOT NULL,
    acquisition_date DATE NOT NULL
);
CREATE TABLE IF NOT EXISTS pharma.orders (
    order_id BIGINT PRIMARY KEY,
    customer_id INTEGER NOT NULL
        REFERENCES pharma.customers(customer_id),
    sales_rep_id INTEGER NOT NULL
        REFERENCES pharma.sales_reps(sales_rep_id),
    order_date DATE NOT NULL,
    order_status VARCHAR(20) NOT NULL,
    payment_method VARCHAR(30) NOT NULL,
    payment_terms_days SMALLINT NOT NULL
        CHECK (payment_terms_days >= 0)
);
CREATE TABLE IF NOT EXISTS pharma.order_items (
    order_item_id BIGINT PRIMARY KEY,
    order_id BIGINT NOT NULL
        REFERENCES pharma.orders(order_id),
    product_id INTEGER NOT NULL
        REFERENCES pharma.products(product_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_list_price NUMERIC(10,2) NOT NULL
        CHECK (unit_list_price > 0),
    discount_rate NUMERIC(5,4) NOT NULL
        CHECK (discount_rate BETWEEN 0 AND 1),
    unit_cost NUMERIC(10,2) NOT NULL
        CHECK (unit_cost >= 0),
    UNIQUE (order_id, product_id)
);