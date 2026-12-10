
# Pharma Customer Intelligence Platform

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## Project Overview

An end-to-end customer intelligence platform designed for a simulated
B2B dietary supplements distribution company operating across Greece.

The project combines data engineering, business analytics, machine
learning, and business intelligence to support commercial decision-making,
customer retention, profitability analysis, and sales planning.

The business assumptions are informed by practical experience in
pharmaceutical and dietary supplements sales.

> **Development status:** The business simulation configuration has been
> implemented. Synthetic data generation, database integration, machine
> learning models, and dashboards are planned for subsequent stages.

## Business Objectives

- Identify customer segments based on purchasing behavior.
- Predict customer churn and identify at-risk accounts.
- Forecast future sales and product demand.
- Estimate Customer Lifetime Value (CLV).
- Analyze customer profitability and sales concentration.
- Identify cross-selling and premium product opportunities.
- Evaluate commercial performance across sales channels and territories.
- Support commercial decisions through interactive dashboards.

## Dataset Design

The project uses a synthetic transactional data simulation designed
to reflect realistic B2B commercial activity.

| Parameter | Simulation Target |
|---|---:|
| Simulation period | 2023–2025 |
| Active customers by the end of 2025 | 1,500 |
| Products | 200 |
| Product categories | 12 |
| Standard products | 184 |
| Premium products | 16 |
| Sales representatives | 15 |
| Area Sales Representatives | 12 |
| Key Account Managers | 3 |
| Sales channels | 4 |
| Geographic regions | 13 |
| Target gross profit margin | 25% |
| Gross margin tolerance | ±2 percentage points |

### Annual Business Evolution

| Year | Active Customer Target | Net Revenue Target | Revenue Growth |
|---|---:|---:|---:|
| 2023 | 1,200 | EUR 15.13 million | — |
| 2024 | 1,350 | EUR 16.95 million | 12% |
| 2025 | 1,500 | EUR 19.49 million | 15% |

Customer targets represent year-end active accounts rather than the
total number of unique customers throughout the simulation period.

The customer population will evolve through acquisition and churn.

### Sales Channels

| Channel | 2025 Customer Target | Annual Order Frequency | Avg. SKUs per Order | Avg. Quantity per SKU | Avg. Discount | Annual Churn |
|---|---:|---:|---:|---:|---:|---:|
| Pharmacies | 1,300 | 6 | 15 | 3 | 15% | 5% |
| E-shops | 120 | 18 | 35 | 8 | 25% | 7% |
| Wholesalers | 50 | 30 | 70 | 12 | 30% | 4% |
| Retail Chains | 30 | 24 | 50 | 12 | 27% | 5% |

### Product Portfolio

The simulated company operates a diversified portfolio of 200
dietary supplement products across 12 categories.

The pricing strategy distinguishes between standard and premium
products, with category-specific wholesale price ranges.

| Price Tier | Products | Portfolio Share |
|---|---:|---:|
| Standard | 184 | 92% |
| Premium | 16 | 8% |

Premium products are designed to have higher gross profit margins
on average, while retaining variability in acquisition costs and
commercial discounts.

### Product Popularity

The simulation targets an uneven distribution of product revenue.

| Popularity Segment | Products | Portfolio Share | Target Revenue Share |
|---|---:|---:|---:|
| Best Sellers | 40 | 20% | 65% |
| Medium Sellers | 60 | 30% | 25% |
| Slow Movers | 100 | 50% | 10% |

Product popularity and price tier are treated as separate dimensions.

Revenue concentration targets will be calibrated during synthetic
transaction generation.

### Geographic Coverage and Sales Organization

The simulated company operates across all 13 administrative
regions of Greece.

Its commercial organization consists of:

- 12 Area Sales Representatives responsible for pharmacy accounts
  across assigned geographic territories.
- 3 Key Account Managers responsible for e-shops, wholesalers,
  and retail chains.

### Simulation Characteristics

The simulation is designed to incorporate:

- Channel-specific purchasing behavior
- Customer-level purchasing preferences
- Product popularity and revenue concentration
- Standard and premium pricing strategies
- Seasonal demand patterns
- Commercial discount agreements
- Customer acquisition and churn
- Annual revenue growth
- Historical price and acquisition cost changes
- Geographic customer distribution
- Sales territory assignments
- Random demand fluctuations

All financial and commercial figures represent simulation targets
rather than actual company data or validated market statistics.

Actual generated results will be evaluated against these targets
during the data validation and calibration stages.

## Planned Architecture

```mermaid
flowchart TD
    A[Central Configuration] --> B[Synthetic Data Generation]
    B --> C[Raw CSV Data]
    C --> D[Data Quality and ETL]
    D --> E[PostgreSQL Data Warehouse]
    E --> F[Exploratory Data Analysis]
    E --> G[Feature Engineering]
    G --> H[Customer Segmentation]
    G --> I[Churn Prediction]
    G --> J[Sales Forecasting]
    G --> K[Customer Lifetime Value]
    E --> L[Power BI Dashboard]
    H --> L
    I --> L
    J --> L
    K --> L
```

## Technology Stack

### Current

- Python 3.13
- NumPy
- pandas
- Faker
- Git and GitHub
- SciPy

### Planned

- PostgreSQL
- SQL
- scikit-learn
- Jupyter Notebook
- Power BI
- pytest

## Repository Structure

```text
pharma-customer-intelligence-platform/
├── config/
│   ├── __init__.py
│   ├── geographic_catalog.py
│   ├── product_catalog.py
│   └── settings.py
├── data/
│   └── raw/
│       └── .gitkeep
├── documentation/
│   ├── business_rules.md
│   └── database_schema.md
├── src/
│   ├── __init__.py
│   ├── data_generation/
│   │   ├── __init__.py
│   │   ├── calibrate_geography.py
│   │   ├── customer_names.py
│   │   ├── generate_acquisitions.py
│   │   ├── generate_channels.py
│   │   ├── generate_churn.py
│   │   ├── generate_customer_behavior.py
│   │   ├── generate_customers.py
│   │   ├── generate_products.py
│   │   ├── generate_sales_reps.py
│   │   ├── plan_geography.py
│   │   └── simulate_customer_lifecycle.py
│   └── utils/
│       ├── __init__.py
│       └── text_utils.py
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

Additional repository components will be introduced
as development progresses.

## Documentation

The project separates executable simulation parameters from
business and technical documentation.

| Resource | Description | Status |
|---|---|---|
| [Central Configuration](config/settings.py) | Simulation parameters and business rules | Implemented |
| [Business Rules](documentation/business_rules.md) | Detailed business assumptions and simulation logic | Implemented |
| [Database Schema](documentation/database_schema.md) | Relational model, data types, keys, and constraints | Designed |
| Data Dictionary | Detailed dataset field definitions | Planned |

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/pasxalisag/pharma-customer-intelligence-platform.git
cd pharma-customer-intelligence-platform
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Verify the configuration

```bash
python -c "from config.settings import N_PRODUCTS, ACTIVE_CUSTOMER_TARGETS; print(N_PRODUCTS, ACTIVE_CUSTOMER_TARGETS[2025])"
```

Expected output:

```text
200 1500
```

### 6. Verify the product portfolio

```bash
python -c "from config.settings import N_STANDARD_PRODUCTS, N_PREMIUM_PRODUCTS; print(N_STANDARD_PRODUCTS, N_PREMIUM_PRODUCTS)"
```

Expected output:

```text
184 16
```

## Synthetic Data Generation

The synthetic data generation layer is implemented through
independent, reusable Python modules.

Each generator is responsible for data creation, validation,
and export.

### Generator Implementation Status

| Dataset | Generator | Status |
|---|---|---|
| Channels | [generate_channels.py](src/data_generation/generate_channels.py) | Implemented |
| Sales Representatives | [generate_sales_reps.py](src/data_generation/generate_sales_reps.py) | Implemented |
| Products | [generate_products.py](src/data_generation/generate_products.py) | Implemented |
| Customers | [generate_customers.py](src/data_generation/generate_customers.py) | Initial population implemented |
| Customer Behavior | [Generator](src/data_generation/generate_customer_behavior.py) | Implemented |
| Customer Lifecycle | [Simulator](src/data_generation/simulate_customer_lifecycle.py) | Implemented |
| Geographic Planning | [Planner](src/data_generation/plan_geography.py) | Implemented |
| Geographic Calibration | [Validator](src/data_generation/calibrate_geography.py) | Implemented |
| Orders | - | Planned |
| Order Items | - | Planned |

### Generate Sales Channels

From the repository root, with the virtual environment
activated, run:

```bash
python -m src.data_generation.generate_channels
```

Expected output file:

`data/raw/channels.csv`

The generated dataset contains four sales channels
and two columns:

- channel_id
- channel_name

The generator validates:

- Expected column names and order
- Expected number of records
- Missing values
- Integer identifiers
- Primary key uniqueness
- Channel name uniqueness
- Channel identifier mapping

Generated datasets are excluded from version control
and can be reproduced by executing the corresponding
Python modules.

### Generate Sales Representatives

```bash
python -m src.data_generation.generate_sales_reps
```

Output: `data/raw/sales_reps.csv`

- 15 sales representatives and 8 columns.
- 12 Area Sales Representatives and 3 Key Account Managers.
- Reproducible synthetic Greek names in Latin characters.
- Hiring dates between 2015 and 2022.
- Schema, integrity and business rule validation.

### Generate Products

```bash
python -m src.data_generation.generate_products
```

Output: `data/raw/products.csv`

- 200 products across 12 categories.
- 184 standard and 16 premium products.
- Reproducible synthetic product names and packaging.
- Beta-distributed standard prices.
- Uniformly distributed premium prices.
- Tier-specific unit cost distributions.
- Product launch dates between 2015 and 2022.
- Schema, financial and business rule validation.

### Generate Customers

```bash
python -m src.data_generation.generate_customers
```

Output: `data/raw/customers.csv`

- 1,100 initial customers across four sales channels.
- Coverage of all 13 Greek administrative regions.
- Channel-specific geographic distributions.
- Unique synthetic business names.
- Sales representative assignments.
- Historical acquisition dates between 2015 and 2022.
- Schema and business rule validation.
- Customer acquisition and churn simulation planned.

### Generate Customer Behavior

Run:

```bash
python -m src.data_generation.generate_customer_behavior
```

Output: `data/raw/customer_behavior.csv`

- 1,100 initial customer profiles
- 9 continuous behavioral variables
- 12 product category preferences
- Gaussian Copula for correlated behavior
- Lognormal, Beta and Dirichlet distributions
- Reproducible generation and automated validation

Behavioral profiles are internal simulation data and are
excluded from analytical datasets and ML training features.


### Simulate Customer Lifecycle

Run:

```bash
python -m src.data_generation.simulate_customer_lifecycle
```

| Year | Opening | Churned | Acquired | Closing |
|---|---:|---:|---:|---:|
| 2023 | 1100 | 56 | 156 | 1200 |
| 2024 | 1200 | 62 | 212 | 1350 |
| 2025 | 1350 | 70 | 220 | 1500 |

Final simulation results:

- 1,688 unique customers
- 588 customer acquisitions
- 188 churned customers
- 1,500 active customers at year-end 2025
- Exact geographic targets across 52 region-channel combinations
- Weighted probabilistic churn
- Multi-year geographic planning
- Targeted customer acquisitions
- No relocation of existing customers

Output files:

| File | Records |
|---|---:|
| customers.csv | 1688 |
| active_customers.csv | 1500 |
| customer_behavior.csv | 1688 |
| churn_history.csv | 188 |
| customer_lifecycle.csv | 1688 |
| annual_summary.csv | 3 |

Geographic validation:

```bash
python -m src.data_generation.calibrate_geography
```

All geographic targets are satisfied with zero deviation
for the default random seed (42).

Latent behavioral and lifecycle data are internal simulation
inputs and must not be used directly as ML features.

### Order Generation

The order generation module simulates customer purchasing
activity throughout the 2023–2025 period.

Key characteristics:

- Negative Binomial order frequency distribution.
- Customer-specific purchasing frequency.
- Active customer exposure adjustment.
- Customer-specific seasonal purchasing patterns.
- Acquisition and churn date constraints.
- Stable customer payment profiles.
- Reproducible random number generation.
- Referential integrity and business rule validation.

#### Generated Orders

| Year | Orders |
|------|-------:|
| 2023 | 9,548 |
| 2024 | 10,568 |
| 2025 | 11,792 |
| Total | 31,908 |

#### Order Status Distribution

| Status | Orders |
|--------|-------:|
| Completed | 30,951 |
| Cancelled | 638 |
| Pending | 319 |

The generated orders dataset contains 31,908 records
and 7 columns.

Output: `data/raw/orders.csv`

### Order Items Generation

The order items module generates product-level transactions
using customer-specific purchasing behavior.

Key characteristics:

- Negative Binomial basket size distribution.
- Weighted product selection without replacement.
- Customer-specific category and product preferences.
- Product popularity and repeat purchase behavior.
- Shifted Negative Binomial quantity distribution.
- Historical annual prices and costs.
- Customer-specific discounts using Beta distribution.
- Referential integrity and business rule validation.

#### Generated Transactional Dataset

| Metric | Value |
|--------|------:|
| Orders | 31,908 |
| Order Items | 917,724 |
| Total Units | 7,814,001 |
| Average Basket Size | 28.76 |
| Duplicate Order-Product Pairs | 0 |
| Order Coverage | 100% |

Output: `data/raw/order_items.csv`

These figures represent the initial synthetic dataset
before financial calibration and include all order statuses.

## Financial Calibration

The synthetic dataset has been calibrated against predefined
commercial and financial targets.

| Year | Revenue Deviation | Gross Margin |
|---|---:|---:|
| 2023 | -0.4161% | 24.9929% |
| 2024 | -0.3432% | 24.9894% |
| 2025 | -0.3266% | 24.9902% |

### Calibration Results

- Revenue deviation within ±0.5%.
- Annual gross margin approximately 25%.
- Channel-specific discount targets achieved.
- Product revenue concentration approximately 65/25/10.
- Premium gross margin: 32.63%.
- Standard gross margin: 24.19%.
- No annual price or cost growth violations.
- Full base-year product cost consistency.

### Dataset Volume

- 1,688 unique customers
- 200 products
- 34,130 orders
- 984,947 order items
- 8,333,327 units

### Methodology

Revenue calibration uses an iterative search algorithm
to adjust annual order frequency factors.

Gross margin calibration uses mathematically derived
cost adjustment factors.

Calibration results are specific to random seed 42.
Convergence is not guaranteed for alternative seeds.

## Synthetic Data Generation Pipeline

Generate and validate the complete synthetic dataset
with a single command:

    python -m src.data_generation.generate_all

The pipeline integrates master data generation,
customer lifecycle simulation, transactional data
generation, financial validation and CSV export.

### Final Dataset Validation

- 11 CSV files generated successfully.
- Zero duplicate records.
- Zero primary key violations.
- Zero orphan foreign keys.
- Zero unexpected missing values.
- Full reproducibility verified using SHA-256.

### Performance and Reproducibility

- 984,947 order items generated.
- Execution time: approximately 54 seconds
  in the tested environment.
- SHA-256 reproducibility verified across
  consecutive executions using seed 42.
- All integrated validation checks passed.

## Data Quality & Automated Testing

The project includes 35 automated tests using pytest,
covering:

- Dataset inventory and dimensions
- Missing values and duplicate records
- Primary and foreign key integrity
- Order and transaction consistency
- Pricing, costs and discount validation
- Customer lifecycle and geographic distribution
- Annual revenue and gross margin targets
- Product popularity distribution

### Run Tests

```bash
python -m src.data_generation.generate_all
python -m pytest
```

Generate the synthetic datasets before running the tests.

All 35 tests passed successfully for the calibrated
simulation using random seed 42.

## PostgreSQL & ETL Pipeline

The platform uses PostgreSQL 18 with a normalized
relational database and a dedicated ETL pipeline.

### Database Architecture

- 6 relational tables
- 6 additional indexes
- 7 analytical SQL views
- 1,020,984 database records
- Dedicated ETL user with restricted permissions
- Environment-based database credentials

### Database Setup

Install PostgreSQL 18 and ensure that psql is
available in the system PATH.

For a fresh database installation, run:

```bash
psql -U postgres -d postgres -v ON_ERROR_STOP=1 -f sql/schema/00_create_database.sql

psql -U postgres -d pharma_customer_intelligence -v ON_ERROR_STOP=1 -f sql/schema/01_create_tables.sql

psql -U postgres -d pharma_customer_intelligence -v ON_ERROR_STOP=1 -f sql/schema/02_create_indexes.sql

psql -U postgres -d pharma_customer_intelligence -v ON_ERROR_STOP=1 -f sql/schema/03_grant_permissions.sql
```

Execute the SQL files in `sql/views/` in numerical
order, followed by `04_grant_view_permissions.sql`.

Copy `.env.example` to `.env` and configure
the database credentials.

### Data Loading

```bash
python -m src.etl.load_data
```

The pipeline uses PostgreSQL COPY, transactional
full-refresh loading and automated row count validation.

### Database Validation

- Row count validation: PASSED
- Annual revenue validation: PASSED
- Gross margin validation: PASSED
- ETL reload test: PASSED
- Analytical views consistency: PASSED

Total net revenue: €51,393,202.26.

## Exploratory Data Analysis (EDA)

The exploratory analysis consists of four Jupyter
notebooks and 46 analytical visualizations.

| Notebook | Analysis |
|---|---|
| 01_sales_overview | Revenue, growth and profitability |
| 02_customer_analysis | Customer behavior and concentration |
| 03_product_analysis | Product performance and ABC classification |
| 04_temporal_analysis | Trends, seasonality and stationarity |

### Key Findings

- Total net revenue: €51.39 million.
- 1,639 purchasing customers.
- 72 products generate approximately 80% of revenue.
- Premium products achieve a 32.63% gross margin.
- Wholesalers generate 48.78% of total revenue.
- Strong revenue trend and annual seasonality.

### Forecasting Limitations

December 2025 is affected by the simulation
boundary and pending orders.

Forecasting will use 35 monthly observations,
excluding December 2025.

All findings are based on synthetic data.

## Feature Engineering

The automated feature engineering pipeline generates
customer-level monthly snapshots from PostgreSQL data.

- 36,785 customer-snapshot records
- 94 candidate features across 7 feature groups
- 25 monthly snapshots
- 90, 180 and 365-day observation windows
- Temporal filtering to prevent future transaction leakage
- Missing value handling
- Duplicate feature removal
- Cross-feature consistency validation
- 46 automated tests, including 11 feature engineering tests

### Generate Features

```bash
python -m src.features.generate_features
```

### Output

`data/features/customer_features.csv`

Detailed methodology and limitations are available in
[Feature Engineering Documentation](documentation/feature_engineering.md).

## Development Roadmap

- [x] Development environment setup
- [x] Initial business requirements and dataset design
- [x] Initial project architecture
- [x] Central configuration
- [x] Expanded business simulation configuration
- [x] Business rules documentation
- [x] Relational database schema design and documentation
- [x] Synthetic master data generation
- [x] Sales channels generator
- [x] Sales representatives generator
- [x] Products generator
- [x] Initial customer population generator
- [x] Customer purchasing behavior generator
- [x] Customer acquisition and churn simulation
- [x] Customer lifecycle integration
- [x] Multi-year geographic calibration
- [x] Lifecycle validation and CSV export
- [x] Customers generator
- [x] Synthetic transactional data generation
- [x] Financial calibration
- [x] Unified data generation pipeline
- [x] Final dataset export and validation
- [x] Data quality and automated validation
- [x] PostgreSQL database and ETL pipeline
- [x] Exploratory data analysis
- [x] Feature engineering
- [ ] Customer segmentation
- [ ] Customer churn prediction
- [ ] Sales forecasting
- [ ] Customer Lifetime Value modeling
- [ ] Power BI dashboard
- [ ] Final testing and documentation

## Reproducibility

The project uses centralized configuration and controlled random
seeds to support reproducible synthetic data generation.

Business simulation parameters are maintained in
[config/settings.py](config/settings.py).

Generated datasets and trained model artifacts are excluded from
version control. Instructions for reproducing them will be provided
as the corresponding components are implemented.

## Data Disclaimer

All datasets generated for this project will be synthetic.

No confidential company data, real customer records, or proprietary
commercial information are used.

The simulation assumptions are not intended to represent verified
industry benchmarks.

Model performance on synthetic data should not be interpreted as
evidence of performance in a real production environment.

## Author

Paschalis Angelopoulos

Background in Mathematics, Data Science, Machine Learning,
pharmaceutical sales, and SAP Master Data Management.

GitHub: https://github.com/pasxalisag

## License

This project is licensed under the MIT License.
