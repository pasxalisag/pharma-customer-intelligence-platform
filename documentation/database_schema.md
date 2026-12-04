
# Database Schema

## 1. Overview

This document defines the planned relational database schema
for the Pharma Customer Intelligence Platform.

The operational data model represents the commercial activity
of a simulated B2B dietary supplements distributor.

The schema is designed for PostgreSQL and separates reference
data, master data, and transactional data.

A separate analytical model will be developed for reporting,
business intelligence, and machine learning.

## 2. Database Design Principles

- Relational data modeling
- Primary and foreign key integrity
- Separation of master and transactional data
- Historical transaction accuracy
- Appropriate financial data types
- Controlled data redundancy
- Reproducible synthetic data generation
- Prevention of machine learning data leakage

## 3. Table Overview

| Table | Data Type | Grain |
|---|---|---|
| channels | Reference Data | One row per sales channel |
| sales_reps | Master Data | One row per sales representative |
| products | Master Data | One row per product |
| customers | Master Data | One row per unique customer |
| orders | Transactional Data | One row per order |
| order_items | Transactional Data | One row per distinct product within an order |

## 4. Entity Relationship Diagram

```mermaid
erDiagram
    CHANNELS ||--o{ CUSTOMERS : classifies
    SALES_REPS ||--o{ CUSTOMERS : manages
    SALES_REPS ||--o{ ORDERS : handles
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : appears_in

    CHANNELS {
        SMALLINT channel_id PK
        VARCHAR channel_name UK
    }

    SALES_REPS {
        INTEGER sales_rep_id PK
        VARCHAR rep_code UK
        VARCHAR first_name
        VARCHAR last_name
        VARCHAR sales_role
        VARCHAR territory
        DATE hire_date
        BOOLEAN is_active
    }

    PRODUCTS {
        INTEGER product_id PK
        VARCHAR sku UK
        VARCHAR product_name
        VARCHAR category
        VARCHAR price_tier
        NUMERIC list_price
        NUMERIC unit_cost
        DATE launch_date
        BOOLEAN is_active
    }

    CUSTOMERS {
        INTEGER customer_id PK
        VARCHAR customer_name
        SMALLINT channel_id FK
        INTEGER sales_rep_id FK
        VARCHAR region
        VARCHAR city
        VARCHAR postal_code
        DATE acquisition_date
    }

    ORDERS {
        BIGINT order_id PK
        INTEGER customer_id FK
        INTEGER sales_rep_id FK
        DATE order_date
        VARCHAR order_status
        VARCHAR payment_method
        SMALLINT payment_terms_days
    }

    ORDER_ITEMS {
        BIGINT order_item_id PK
        BIGINT order_id FK
        INTEGER product_id FK
        INTEGER quantity
        NUMERIC unit_list_price
        NUMERIC discount_rate
        NUMERIC unit_cost
    }
```

## 5. Reference Data

### 5.1 Channels

Table name: `channels`

Stores the available commercial sales channels.

| Column | PostgreSQL Type | Constraints |
|---|---|---|
| channel_id | SMALLINT | PRIMARY KEY |
| channel_name | VARCHAR(50) | NOT NULL, UNIQUE |

Reference records:

| channel_id | channel_name |
|---:|---|
| 1 | Pharmacies |
| 2 | E-shops |
| 3 | Wholesalers |
| 4 | Retail Chains |

The sales channel configuration remains in the central
simulation configuration rather than the reference table.

## 6. Master Data

### 6.1 Sales Representatives

Table name: `sales_reps`

Stores the company's commercial workforce.

| Column | PostgreSQL Type | Constraints |
|---|---|---|
| sales_rep_id | INTEGER | PRIMARY KEY |
| rep_code | VARCHAR(10) | NOT NULL, UNIQUE |
| first_name | VARCHAR(50) | NOT NULL |
| last_name | VARCHAR(50) | NOT NULL |
| sales_role | VARCHAR(30) | NOT NULL |
| territory | VARCHAR(100) | NOT NULL |
| hire_date | DATE | NOT NULL |
| is_active | BOOLEAN | NOT NULL |

Allowed sales roles:

- Area Sales Representative
- Key Account Manager

Business rules:

- The company has 15 sales representatives.
- Twelve representatives manage pharmacy territories.
- Three Key Account Managers manage non-pharmacy channels.
- Sales representatives cannot handle orders before their hire date.
- The sales representative ID is a surrogate key.
- The representative code is a unique business identifier.

### 6.2 Products

Table name: `products`

Stores the product portfolio and base-year commercial values.

| Column | PostgreSQL Type | Constraints |
|---|---|---|
| product_id | INTEGER | PRIMARY KEY |
| sku | VARCHAR(20) | NOT NULL, UNIQUE |
| product_name | VARCHAR(150) | NOT NULL |
| category | VARCHAR(80) | NOT NULL |
| price_tier | VARCHAR(20) | NOT NULL |
| list_price | NUMERIC(10,2) | NOT NULL, CHECK > 0 |
| unit_cost | NUMERIC(10,2) | NOT NULL, CHECK >= 0 |
| launch_date | DATE | NOT NULL |
| is_active | BOOLEAN | NOT NULL |

Allowed price tiers:

- Standard
- Premium

Business rules:

- The product portfolio contains 200 products.
- Each product belongs to one of 12 configured categories.
- The portfolio contains 184 standard and 16 premium products.
- SKU codes must be unique.
- Product sales cannot occur before the launch date.
- Product master prices and costs represent 2023 reference values.
- Historical transaction prices and costs are stored in order items.
- Internal simulation popularity assignments are not exposed
  as product master attributes.

### 6.3 Customers

Table name: `customers`

Stores customer master data.

| Column | PostgreSQL Type | Constraints |
|---|---|---|
| customer_id | INTEGER | PRIMARY KEY |
| customer_name | VARCHAR(150) | NOT NULL |
| channel_id | SMALLINT | NOT NULL, FOREIGN KEY |
| sales_rep_id | INTEGER | NOT NULL, FOREIGN KEY |
| region | VARCHAR(50) | NOT NULL |
| city | VARCHAR(80) | NOT NULL |
| postal_code | VARCHAR(10) | NOT NULL |
| acquisition_date | DATE | NOT NULL |

Foreign keys:

- channel_id references channels(channel_id).
- sales_rep_id references sales_reps(sales_rep_id).

Business rules:

- Each customer belongs to one sales channel.
- Each customer has one assigned sales representative.
- Pharmacy customers are assigned according to territory.
- Non-pharmacy customers are assigned to the appropriate
  Key Account Manager.
- Customer locations must be geographically consistent.
- Orders cannot occur before customer acquisition.
- Customer identifiers remain unique throughout the simulation.
- Churned customers remain in the historical customer master.
- Internal churn state is not exposed as a predictive feature.

## 7. Transactional Data

### 7.1 Orders

Table name: `orders`

Stores order-level transaction information.

| Column | PostgreSQL Type | Constraints |
|---|---|---|
| order_id | BIGINT | PRIMARY KEY |
| customer_id | INTEGER | NOT NULL, FOREIGN KEY |
| sales_rep_id | INTEGER | NOT NULL, FOREIGN KEY |
| order_date | DATE | NOT NULL |
| order_status | VARCHAR(20) | NOT NULL |
| payment_method | VARCHAR(30) | NOT NULL |
| payment_terms_days | SMALLINT | NOT NULL, CHECK >= 0 |

Foreign keys:

- customer_id references customers(customer_id).
- sales_rep_id references sales_reps(sales_rep_id).

#### Order Status

| Status | Target Distribution | Revenue Eligible |
|---|---:|---|
| Completed | 97% | Yes |
| Cancelled | 2% | No |
| Pending | 1% | No |

Pending orders represent unresolved orders near the end
of the simulation period.

The status distribution is a simulation target rather
than an exact row-level requirement.

The order status represents the final observed status
at the simulation cutoff date.

#### Payment Terms

| Channel | Baseline Payment Terms |
|---|---:|
| Pharmacies | 90 days |
| E-shops | 30 days |
| Wholesalers | 15 days |
| Retail Chains | 30 days |

Allowed payment methods:

- Bank Transfer
- Cash on Delivery
- Cheque

Cash on Delivery overrides the baseline payment terms
and requires zero credit days.

Payment terms represent contractual credit periods,
not actual payment delays.

Payment receipts, outstanding balances, and payment
settlement dates are outside the current scope.

#### Additional Business Rules

- Each order belongs to exactly one customer.
- Each order records its historical sales representative.
- Each order must contain at least one order item.
- Order dates must fall within the simulation period.
- Cancelled and pending orders retain their order items
  for order activity analysis.
- Only completed orders contribute to realized sales
  and realized cost of goods sold.

### 7.2 Order Items

Table name: `order_items`

Stores individual product lines within customer orders.

| Column | PostgreSQL Type | Constraints |
|---|---|---|
| order_item_id | BIGINT | PRIMARY KEY |
| order_id | BIGINT | NOT NULL, FOREIGN KEY |
| product_id | INTEGER | NOT NULL, FOREIGN KEY |
| quantity | INTEGER | NOT NULL, CHECK > 0 |
| unit_list_price | NUMERIC(10,2) | NOT NULL, CHECK > 0 |
| discount_rate | NUMERIC(5,4) | NOT NULL, CHECK between 0 and 1 |
| unit_cost | NUMERIC(10,2) | NOT NULL, CHECK >= 0 |

Foreign keys:

- order_id references orders(order_id).
- product_id references products(product_id).

Additional unique constraint:

```sql
UNIQUE (order_id, product_id)
```

Business rules:

- Each order item references a valid order.
- Each order item references a valid product.
- Product quantities must be positive integers.
- Discounts must respect channel-specific boundaries.
- Historical list prices and unit costs must be preserved.
- A product may appear only once within an order.
- Product assortment must respect channel-specific limits.
- Products must be available on the order date.

## 8. Relationship Summary

| Parent Table | Child Table | Cardinality | Foreign Key |
|---|---|---|---|
| channels | customers | One-to-Many | channel_id |
| sales_reps | customers | One-to-Many | sales_rep_id |
| customers | orders | One-to-Many | customer_id |
| sales_reps | orders | One-to-Many | sales_rep_id |
| orders | order_items | One-to-Many | order_id |
| products | order_items | One-to-Many | product_id |

All child foreign keys are mandatory.

Parent records may exist without associated transactions,
except that generated orders must contain at least one item.

## 9. Financial Calculations

Financial measures are derived from transactional data
rather than stored redundantly in the operational tables.

All financial amounts are expressed in EUR, excluding VAT.

For completed orders:

    Gross Sales = Quantity * Unit List Price

    Discount Amount = Gross Sales * Discount Rate

    Net Sales = Gross Sales - Discount Amount

    COGS = Quantity * Unit Cost

    Gross Profit = Net Sales - COGS

    Gross Profit Margin = Gross Profit / Net Sales

Gross profit margin is undefined when net sales equal zero.

Aggregated gross profit margin must be calculated using
total gross profit divided by total net sales.

Cancelled and pending orders must be excluded from
realized financial measures.

Their potential order values may be analyzed separately.

Financial rounding conventions will be finalized before
transaction generation and applied consistently across
Python, PostgreSQL, and Power BI.

## 10. Data Integrity

### 10.1 Entity Integrity

Every table must contain a unique, non-null primary key.

### 10.2 Referential Integrity

Every foreign key must reference an existing parent record.

### 10.3 Domain Integrity

Column values must respect their defined data types,
allowed values, and numerical boundaries.

### 10.4 Temporal Integrity

The generated data must satisfy chronological constraints:

- Order date must not precede customer acquisition.
- Order date must not precede product launch.
- Order date must not precede representative hire date.
- Order date must fall within the simulation period.

### 10.5 Cross-Table Business Validation

The following rules require generator or ETL validation,
or additional database enforcement:

- Customer and representative territory compatibility
- Customer and representative channel compatibility
- Channel-specific discount boundaries
- Channel-specific order assortment limits
- Product availability on the order date
- At least one order item per order
- Payment method and payment term compatibility

## 11. Planned Indexing Strategy

The initial indexing strategy will support common
transactional joins and analytical queries.

| Table | Proposed Index Columns |
|---|---|
| customers | channel_id |
| customers | sales_rep_id |
| orders | customer_id, order_date |
| orders | sales_rep_id |
| orders | order_date |
| order_items | product_id |

The unique constraint on order_id and product_id also
provides an index beginning with order_id.

Primary keys and unique constraints create their own
indexes in PostgreSQL.

Additional indexes will be evaluated using query execution
plans after database population.

## 12. Planned Data Loading Sequence

Data must be generated and loaded in dependency order:

1. channels
2. sales_reps
3. products
4. customers
5. orders
6. order_items

Parent records must exist before dependent child records
are loaded.

## 13. Analytical Data Model

The operational relational schema will serve as the
foundation for a separate analytical layer.

Planned analytical tables include:

- FactSales
- DimDate
- DimCustomer
- DimProduct
- DimSalesRep

The analytical sales fact table will use order item grain.

Additional customer-level and time-series datasets will
be developed for machine learning.

Planned analytical applications include:

- Customer segmentation
- Churn prediction
- Sales forecasting
- Customer Lifetime Value
- Customer profitability analysis
- Sales performance reporting

## 14. Machine Learning Considerations

Features must be constructed using information available
at the relevant prediction date.

Future transactions must not be used in historical features.

Final observed order status must not be treated as
historically available unless the status was known
at the prediction date.

The initial schema does not include order status history.

This limitation must be addressed through explicit
simulation assumptions or a schema extension before
time-sensitive predictive modeling.

Internal simulation variables, including latent churn
risk and assigned product popularity, must not be used
directly as predictive features.

## 15. Scope and Limitations

The initial database schema does not include:

- Inventory management
- Supplier management
- Purchase orders
- Invoices and credit notes
- Product returns
- Actual payment settlements
- Accounts receivable
- Historical price master tables
- Order status history
- Historical customer assignment tables

These components may be introduced in future versions
if required by the analytical use cases.

The initial schema is intentionally limited to the
commercial customer intelligence scope.

## 16. Implementation Status

This document defines the planned database schema.

PostgreSQL DDL scripts, data loading procedures, database
constraints, and indexes will be implemented during
the database integration stage.

The schema may be refined during synthetic data generation
and data quality validation.

## Generated Dataset Inventory

### Operational Tables

| File | Records | Columns |
|---|---:|---:|
| channels.csv | 4 | 2 |
| sales_reps.csv | 15 | 8 |
| products.csv | 200 | 9 |
| customers.csv | 1,688 | 8 |
| orders.csv | 34,130 | 7 |
| order_items.csv | 984,947 | 7 |

### Simulation Support Tables

| File | Records | Columns |
|---|---:|---:|
| active_customers.csv | 1,500 | 8 |
| annual_summary.csv | 3 | 5 |
| churn_history.csv | 188 | 4 |
| customer_behavior.csv | 1,688 | 22 |
| customer_lifecycle.csv | 1,688 | 4 |

### Validation Results

- No duplicate records.
- No primary key violations.
- No orphan foreign keys.
- No unexpected missing values.
- SHA-256 reproducibility verified.

### Data Usage Restrictions

Operational tables form the core PostgreSQL database.

Simulation support tables are retained for validation
and simulation purposes.

Latent customer behavior variables must not be used
as machine learning features.

Future lifecycle information must not be included
in historical feature calculations.