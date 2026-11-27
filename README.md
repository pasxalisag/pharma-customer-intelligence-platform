
# Pharma Customer Intelligence Platform

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## Project Overview

An end-to-end customer intelligence platform designed for a simulated
dietary supplements distribution company.

The project combines data engineering, business analytics, machine
learning, and business intelligence to support commercial decision-making,
customer retention, and sales planning.

The business assumptions are informed by practical experience in
pharmaceutical and dietary supplements sales.

## Business Objectives

- Identify customer segments based on purchasing behavior.
- Predict customer churn and identify at-risk accounts.
- Forecast future sales and product demand.
- Estimate Customer Lifetime Value (CLV).
- Analyze customer profitability and sales concentration.
- Support commercial decisions through interactive dashboards.

## Dataset Design

The project uses synthetic transactional data designed to reflect
realistic B2B commercial activity.

| Parameter | Target |
|---|---:|
| Simulation period | 2023–2025 |
| Customers | 1,500 |
| Products | 200 |
| Product categories | 12 |
| Sales representatives | 15 |
| Sales channels | 4 |
| Estimated order lines | Approximately 1 million |
| Target annual revenue (2025) | EUR 19.49 million |
| Revenue growth (2024) | 12% |
| Revenue growth (2025) | 15% |

### Sales Channels

| Channel | Customers | Annual Order Frequency | Average SKUs per Order | Average Quantity per SKU | Average Discount | Annual Churn |
|---|---:|---:|---:|---:|---:|---:|
| Pharmacies | 1,300 | 6 | 15 | 3 | 15% | 5% |
| E-shops | 120 | 18 | 35 | 8 | 25% | 7% |
| Wholesalers | 50 | 30 | 70 | 12 | 30% | 4% |
| Retail Chains | 30 | 24 | 50 | 12 | 27% | 5% |

These figures represent simulation targets rather than actual
company data or validated market statistics.

The simulation will incorporate:

- Channel-specific purchasing behavior
- Customer-level purchasing preferences
- Product popularity
- Seasonal demand patterns
- Commercial discount agreements
- Customer acquisition and churn
- Annual business growth
- Random demand fluctuations

## Planned Architecture

```mermaid
flowchart TD
    A[Synthetic Data Generation] --> B[Raw CSV Data]
    B --> C[Data Quality and ETL]
    C --> D[PostgreSQL Data Warehouse]
    D --> E[Exploratory Data Analysis]
    D --> F[Feature Engineering]
    F --> G[Customer Segmentation]
    F --> H[Churn Prediction]
    F --> I[Sales Forecasting]
    F --> J[Customer Lifetime Value]
    D --> K[Power BI Dashboard]
    G --> K
    H --> K
    I --> K
    J --> K
```

## Technology Stack

### Current

- Python 3.13
- NumPy
- pandas
- Faker
- Git and GitHub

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
│   └── settings.py
├── data/
│   └── raw/
│       └── .gitkeep
├── src/
│   ├── __init__.py
│   └── data_generation/
│       └── __init__.py
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

The repository structure will expand as new components are implemented.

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
python -c "from config.settings import N_PRODUCTS, N_CUSTOMERS; print(N_PRODUCTS, N_CUSTOMERS)"
```

Expected output:

```text
200 1500
```

## Development Roadmap

- [x] Development environment setup
- [x] Business requirements and dataset design
- [x] Initial project architecture
- [x] Central configuration
- [ ] Synthetic data generation
- [ ] Data quality and validation
- [ ] PostgreSQL database and ETL pipeline
- [ ] Exploratory data analysis
- [ ] Feature engineering
- [ ] Customer segmentation
- [ ] Customer churn prediction
- [ ] Sales forecasting
- [ ] Customer Lifetime Value modeling
- [ ] Power BI dashboard
- [ ] Final testing and documentation

## Reproducibility

The project uses centralized configuration and controlled random
seeds to support reproducible synthetic data generation.

Generated datasets and trained model artifacts are excluded from
version control. Instructions for reproducing them will be provided
as the corresponding components are implemented.

## Data Disclaimer

All datasets generated for this project are synthetic.

No confidential company data, real customer records, or proprietary
commercial information are used.

Model performance on synthetic data should not be interpreted as
evidence of performance in a real production environment.

## Author

Paschalis Angelopoulos

Background in Mathematics, Data Science, Machine Learning,
pharmaceutical sales, and SAP Master Data Management.

GitHub: https://github.com/pasxalisag

## License

This project is licensed under the MIT License.
