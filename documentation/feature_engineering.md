# Feature Engineering

## Overview

The feature engineering pipeline transforms historical
transactional data into customer-level monthly snapshots.

## Dataset Structure

- 36,785 customer-snapshot records
- 94 candidate features
- 2 identifiers: customer_id and snapshot_date
- 25 monthly snapshots
- Observation windows: 90, 180 and 365 days
- Period: December 2023 to December 2025

## Feature Groups

| Feature Group | Features |
|---|---:|
| Customer Profile | 4 |
| RFM | 9 |
| Purchasing | 12 |
| Profitability | 12 |
| Product Preferences | 42 |
| Pricing | 9 |
| Behavioral Trends | 6 |
| Total | 94 |

## Data Leakage Prevention

- Transactions are restricted to snapshot dates.
- Future transactions are excluded.
- Latent simulation variables are excluded.
- Customer acquisition dates determine snapshot eligibility.
- Completed orders are assumed known on their order dates.

## Missing Value Handling

- Missing transactional metrics are replaced with zero.
- Missing recency is capped at the observation window.
- Undefined ratios are represented as zero.

## Validation

- Unique customer-snapshot combinations
- Temporal boundary checks
- Cross-feature consistency checks
- Missing value and numerical validity checks
- Duplicate feature removal
- 11 feature engineering unit tests
- 46 total automated tests

## Output

`data/features/customer_features.csv`

The dataset is generated locally and excluded from Git.

## Limitations

- All data is synthetic.
- Historical order status availability is assumed.
- December 2025 is affected by pending orders.
- Newly acquired customers may have incomplete observation windows.
- Feature selection and preprocessing remain model-specific.
- Customer and sales representative identifiers require careful handling.
