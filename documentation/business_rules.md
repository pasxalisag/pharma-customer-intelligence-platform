
# Business Rules and Simulation Assumptions

## 1. Purpose

This document defines the business rules, commercial assumptions,
and simulation targets of the Pharma Customer Intelligence Platform.

The project simulates a B2B dietary supplements distribution
company operating across Greece between 2023 and 2025.

The company operates as a commercial distributor rather than
a pharmaceutical or dietary supplements manufacturer.

All assumptions are designed for synthetic data generation
and do not represent verified industry benchmarks.

The executable configuration is maintained in:

[config/settings.py](../config/settings.py)

---

## 2. Simulation Period

| Parameter | Value |
|---|---|
| Start date | 2023-01-01 |
| End date | 2025-12-31 |
| Simulation duration | 3 calendar years |
| Base pricing year | 2023 |
| Currency | EUR |
| Random seed | 42 |

Financial amounts exclude VAT.

The simulation must preserve chronological consistency across
customer acquisition, product availability, orders, pricing,
and customer churn.

---

## 3. Customer Population

### 3.1 Annual Customer Targets

| Year | Year-End Active Customer Target |
|---|---:|
| 2023 | 1,200 |
| 2024 | 1,350 |
| 2025 | 1,500 |

These targets represent active customers at the end of each
calendar year, not the total number of unique customers
throughout the simulation.

The total number of unique customer records may exceed 1,500
due to customer acquisition and churn.

### 3.2 Customer Distribution by Channel

| Channel | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| Pharmacies | 1,040 | 1,170 | 1,300 |
| E-shops | 96 | 108 | 120 |
| Wholesalers | 40 | 45 | 50 |
| Retail Chains | 24 | 27 | 30 |
| Total | 1,200 | 1,350 | 1,500 |

### 3.3 Customer Acquisition

New customers enter the simulation through acquisition events.

Each customer must have an acquisition date.

Customers cannot place orders before their acquisition date.

The number of acquired customers will depend on:

- Annual active customer targets
- Existing customer population
- Customer churn
- Channel-specific growth requirements

The initial customer population and within-year acquisition
patterns will be defined during generator implementation.

### 3.4 Customer Churn

| Channel | Target Annual Churn Rate |
|---|---:|
| Pharmacies | 5% |
| E-shops | 7% |
| Wholesalers | 4% |
| Retail Chains | 5% |

Churn represents the loss of an existing commercial relationship
within the synthetic business simulation.

Customer churn must not be assigned entirely at random.

The simulation should incorporate customer-level differences
in purchasing behavior and latent churn risk.

The simulation's internal churn state must be distinguished
from the analytical churn label used for machine learning.

The analytical definition of churn, observation windows,
prediction horizons, and censoring rules will be established
before churn model development.

### Customer Lifecycle Simulation

Annual customer churn is calculated independently
for each sales channel using half-up rounding.

Customers are selected through weighted sampling
without replacement, based on their latent churn propensity.

The simulation applies the following rules:

- Churn propensity exponent: 1.5
- Minimum selection weight: 0.01
- No customer reactivation
- No churn during the acquisition year
- Uniform acquisition and churn dates within each year
- Exact annual customer and channel targets

Acquisitions are calculated as:

Acquisitions = Closing Target - Opening Customers + Churn

New customers receive individual behavioral profiles
using the existing behavioral generation framework.

The completed simulation contains 1,688 unique customers,
including 588 acquisitions and 188 churned customers.

### Initial Customer Generation

The simulation starts with 1,100 existing customers:

| Channel | Initial Customers |
|---|---:|
| Pharmacies | 953 |
| E-shops | 88 |
| Wholesalers | 37 |
| Retail Chains | 22 |
| Total | 1,100 |

- Initial acquisition dates range from 2015 to 2022.
- Customer names are synthetic, unique and transliterated into Latin characters.
- Regional sampling follows channel-specific geographic weights.
- Cities are sampled uniformly within each selected region.
- Pharmacies are assigned to territorial sales representatives.
- Other channels are assigned to dedicated Key Account Managers.
- Geographic reference data is illustrative, not an official registry.
- Exact year-end population targets will be addressed during acquisition and churn simulation.

---

## 4. Sales Channel Behavior

### 4.1 Annual Purchasing Characteristics

| Channel | Avg. Annual Orders | Avg. SKUs per Order | Avg. Units per SKU |
|---|---:|---:|---:|
| Pharmacies | 6 | 15 | 3 |
| E-shops | 18 | 35 | 8 |
| Wholesalers | 30 | 70 | 12 |
| Retail Chains | 24 | 50 | 12 |

These values are simulation targets for customers with
full-year purchasing exposure, rather than fixed requirements
for every customer.

Customers acquired or lost during a calendar year may have
shorter purchasing exposure.

### 4.2 Order Assortment Limits

| Channel | Minimum Distinct SKUs | Maximum Distinct SKUs |
|---|---:|---:|
| Pharmacies | 1 | 60 |
| E-shops | 5 | 100 |
| Wholesalers | 15 | 180 |
| Retail Chains | 10 | 150 |

Order assortment represents the number of distinct products
included in an order.

The number of distinct products must not exceed the number
of products available on the order date.

Product quantities must be positive integers.

### 4.3 Commercial Discounts

| Channel | Minimum | Target Average | Maximum |
|---|---:|---:|---:|
| Pharmacies | 10% | 15% | 20% |
| E-shops | 20% | 25% | 30% |
| Wholesalers | 25% | 30% | 35% |
| Retail Chains | 22% | 27% | 32% |

Discounts may vary between customers, products, and transactions
within the configured channel-specific boundaries.

Discount variability should reflect differences in commercial
agreements and purchasing behavior.


### 4.4 Order Status Distribution

| Status | Target Share |
|---|---:|
| Completed | 97% |
| Cancelled | 2% |
| Pending | 1% |

Only completed orders contribute to realized revenue
and realized cost of goods sold.

Pending orders should be concentrated near the end
of the simulation period.

Cancelled and pending orders retain their order items
for commercial activity analysis.

### 4.5 Payment Terms

| Channel | Baseline Payment Terms |
|---|---:|
| Pharmacies | 90 days |
| E-shops | 30 days |
| Wholesalers | 15 days |
| Retail Chains | 30 days |

Payment terms represent contractual credit periods,
not actual payment delays.

### 4.6 Payment Methods

Allowed payment methods:

- Bank Transfer
- Cash on Delivery
- Cheque

Cash on Delivery requires zero credit days and overrides
the baseline channel payment terms.

Payment method distributions and customer-level credit
variability will be defined during order generation.


---

## 5. Product Portfolio

### 5.1 Product Categories

| Category | Total Products | Standard | Premium |
|---|---:|---:|---:|
| Vitamins | 40 | 38 | 2 |
| Minerals | 20 | 18 | 2 |
| Multivitamins | 20 | 18 | 2 |
| Omega-3 & Fatty Acids | 5 | 4 | 1 |
| Probiotics & Digestive Health | 12 | 11 | 1 |
| Herbal Supplements | 25 | 23 | 2 |
| Immune Support | 15 | 14 | 1 |
| Joint & Bone Health | 15 | 14 | 1 |
| Sports Nutrition | 15 | 14 | 1 |
| Sleep & Stress Support | 10 | 9 | 1 |
| Beauty & Hair Health | 15 | 14 | 1 |
| Specialty Supplements | 8 | 7 | 1 |
| Total | 200 | 184 | 16 |

### 5.2 Product Pricing Strategy

The product portfolio contains two price tiers:

- Standard products: 92% of the portfolio
- Premium products: 8% of the portfolio

Premium products represent a limited number of higher-value
products within each category.

Premium status and product popularity are separate attributes.

Premium products are not automatically classified as either
best sellers or slow movers.

### 5.3 Base-Year Wholesale List Prices

All price ranges refer to 2023 wholesale list prices,
before commercial discounts and excluding VAT.

| Category | Standard Price Range (EUR) | Premium Price Range (EUR) |
|---|---:|---:|
| Vitamins | 3–15 | 25–32 |
| Minerals | 3–14 | 30–40 |
| Multivitamins | 5–20 | 30–38 |
| Omega-3 & Fatty Acids | 6–22 | 40–45 |
| Probiotics & Digestive Health | 5–18 | 30–40 |
| Herbal Supplements | 4–17 | 28–35 |
| Immune Support | 3–16 | 25–30 |
| Joint & Bone Health | 5–20 | 35–45 |
| Sports Nutrition | 5–25 | 40–55 |
| Sleep & Stress Support | 4–16 | 25–32 |
| Beauty & Hair Health | 5–20 | 30–40 |
| Specialty Supplements | 6–25 | 40–50 |

Standard product prices should generally be concentrated
toward lower and middle price levels.

Premium prices should be generated separately.

The exact statistical distributions and their parameters
will be established during product generator implementation.

The average portfolio list price is an output of the
simulation rather than a fixed financial target.

### Product Generation

- Product names are generated from category-specific catalog templates and packaging variants.
- Standard prices follow a scaled Beta(2, 5) distribution.
- Premium prices follow a uniform distribution within category-specific ranges.
- Cost ratios follow a scaled Beta distribution with a concentration parameter of 10.
- All products were launched between 2015 and 2022.
- The product portfolio remains active throughout the simulation period.
- Base-year prices and costs are rounded to two decimal places.
- Product-specific dosage details are not currently modeled.
- Revenue and gross margin targets require transaction-level calibration.

---

## 6. Product Popularity

### 6.1 Revenue Concentration Targets

| Segment | Products | Portfolio Share | Target Revenue Share |
|---|---:|---:|---:|
| Best Sellers | 40 | 20% | 65% |
| Medium Sellers | 60 | 30% | 25% |
| Slow Movers | 100 | 50% | 10% |

Product popularity should influence purchasing behavior.

However, revenue share must not be interpreted directly
as product selection probability.

Revenue concentration depends on:

- Product selection frequency
- Product quantities
- Wholesale list prices
- Commercial discounts
- Customer preferences
- Sales channel characteristics

The popularity distribution must be calibrated against
generated transaction data.

The feasibility of the target distribution must be evaluated
against channel-specific assortment requirements.

Internal popularity assignments should not be exposed as
predictive features unless equivalent information could
be observed in a real commercial environment.

---

## 7. Financial Targets

### 7.1 Annual Net Revenue

| Year | Target Net Revenue (EUR) | Annual Growth |
|---|---:|---:|
| 2023 | 15,134,394.41 | Base year |
| 2024 | 16,950,521.74 | 12% |
| 2025 | 19,493,100.00 | 15% |

Revenue targets represent sales after commercial discounts
and before VAT.

Actual generated revenue will be evaluated during the
financial calibration stage.

### 7.2 Product Acquisition Costs

Initial acquisition costs are generated as a proportion
of the base-year wholesale list price.

| Price Tier | Minimum Cost Ratio | Target Mean | Maximum Cost Ratio |
|---|---:|---:|---:|
| Standard | 50% | 57% | 65% |
| Premium | 45% | 52% | 60% |

Premium products are designed to achieve higher gross
profit margins on average.

Individual product margins may overlap across price tiers.

### 7.3 Gross Profit Margin

The target company-level gross profit margin is 25%.

| Parameter | Value |
|---|---:|
| Target gross profit margin | 25% |
| Lower tolerance boundary | 23% |
| Upper tolerance boundary | 27% |

The company-level margin must be calculated as:

Gross Profit Margin = Total Gross Profit / Total Net Revenue

It must not be calculated as the arithmetic mean of
individual transaction margin percentages.

Gross profit represents revenue less the acquisition cost
of goods sold.

Operating expenses, salaries, logistics expenses, financing
costs, and taxation are outside the current simulation scope.

### 7.4 Financial Calculations

For each eligible transaction line:

    Gross Sales = Quantity × Unit List Price

    Discount Amount = Gross Sales × Discount Rate

    Net Sales = Gross Sales - Discount Amount

    COGS = Quantity × Unit Cost

    Gross Profit = Net Sales - COGS

    Gross Profit Margin = Gross Profit / Net Sales

Gross profit margin is undefined when net sales equal zero.

Historical transaction prices and costs must be preserved.

Current product prices must not overwrite historical
transaction values.

Only completed orders are eligible for realized financial
calculations.

Financial rounding conventions will be defined before
transactional data generation.

---

## 8. Historical Price and Cost Changes

| Year | Target List Price Growth | Target Acquisition Cost Growth |
|---|---:|---:|
| 2023 | Base year | Base year |
| 2024 | 3% | 4% |
| 2025 | 2% | 3% |

Annual price and cost changes are cumulative.

Individual products may experience different changes around
the configured annual targets.

The exact distributions and calibration methodology will
be established during implementation.

Higher acquisition cost growth may create pressure on
gross profit margins.

This effect should be evaluated during financial calibration.

---

## 9. Geographic Distribution

The simulated company operates across all 13 administrative
regions of Greece.

| Region | Target Customer Share |
|---|---:|
| Attica | 42% |
| Central Macedonia | 16% |
| Thessaly | 6% |
| Western Greece | 4% |
| Crete | 5% |
| Peloponnese | 10% |
| Eastern Macedonia and Thrace | 4% |
| Epirus | 2% |
| Central Greece | 3% |
| South Aegean | 3% |
| North Aegean | 1% |
| Ionian Islands | 2% |
| Western Macedonia | 2% |
| Total | 100% |

These percentages represent aggregate customer distribution
targets.

Channel-specific geographic patterns may differ.

Customer cities and postal codes should be geographically
consistent with their assigned regions.

### Multi-Year Geographic Calibration

Geographic targets are defined in
`config/geographic_catalog.py` through
`REGION_CHANNEL_TARGETS_2025`.

The calibration process includes:

1. Annual geographic target planning.
2. Linear interpolation and largest remainder allocation.
3. Geographic feasibility validation.
4. Constrained weighted churn.
5. Targeted customer acquisitions.
6. Annual and final geographic validation.

Existing customer locations remain unchanged.

The final simulation achieves zero deviation across
all 52 region-channel combinations while preserving
annual population targets and channel churn counts.

Feasibility is confirmed for random seed 42.
Alternative seeds may require additional calibration.

---

## 10. Commercial Organization

The company employs 15 sales professionals:

- 12 Area Sales Representatives
- 3 Key Account Managers

### 10.1 Area Sales Representatives

Area Sales Representatives are responsible for pharmacy accounts.

| Representative | Territory |
|---|---|
| SR001 | Attica - Central |
| SR002 | Attica - North |
| SR003 | Attica - South |
| SR004 | Attica - West |
| SR005 | Attica - East |
| SR006 | Central Macedonia A |
| SR007 | Central and Western Macedonia |
| SR008 | Thessaly and Central Greece |
| SR009 | Peloponnese |
| SR010 | Western Greece, Epirus and Ionian Islands |
| SR011 | Crete and South Aegean |
| SR012 | Eastern Macedonia, Thrace and North Aegean |

Detailed territory boundaries will be defined during
customer master data generation.

### 10.2 Key Account Managers

| Representative | Assigned Channel |
|---|---|
| SR013 | E-shops |
| SR014 | Wholesalers |
| SR015 | Retail Chains |

Key Account Managers are responsible for their assigned
sales channels regardless of customer region.

Customer assignments must remain consistent with
commercial role and territory eligibility.

Historical sales representative assignments must be
preserved at transaction level.

### Sales Representative Generation

- 13 male and 2 female synthetic identities.
- Hiring dates between 2015 and 2022.
- Stable workforce throughout the simulation period.
- Greek names generated using Faker and transliterated using Unidecode.
- Gender is not stored in the dataset or used to determine sales performance.
- Hiring dates follow a discrete uniform distribution.

---

## 11. Seasonality

### 11.1 Monthly Demand Factors

| Month | Raw Seasonality Factor |
|---|---:|
| January | 1.10 |
| February | 1.00 |
| March | 1.05 |
| April | 0.95 |
| May | 1.05 |
| June | 0.95 |
| July | 1.05 |
| August | 0.50 |
| September | 1.20 |
| October | 1.15 |
| November | 1.15 |
| December | 0.90 |

Monthly factors represent relative demand intensity.

The factors are normalized so that their arithmetic
mean equals 1.0.

This prevents the seasonality configuration from
systematically increasing or decreasing annual demand
when monthly exposure is otherwise equal.

Category-specific and channel-specific seasonal patterns
may be introduced during implementation.

---

## 12. Customer Behavioral Simulation

### 12.1 Behavioral Approach

Customer behavior is modeled using continuous latent
variables rather than predefined customer segments.

### 12.2 Behavioral Variables

| Variable | Distribution |
|---|---|
| Order frequency factor | Lognormal |
| Basket size factor | Lognormal |
| Quantity factor | Lognormal |
| Price sensitivity | Beta |
| Discount sensitivity | Beta |
| Premium affinity | Beta |
| Seasonality sensitivity | Beta |
| Loyalty score | Beta |
| Churn propensity | Beta |
| Category preferences | Dirichlet |

### 12.3 Behavioral Dependencies

A Gaussian Copula introduces dependencies between
behavioral variables.

| Variable Pair | Latent Correlation |
|---|---:|
| Order frequency - Basket size | 0.30 |
| Basket size - Quantity | 0.40 |
| Price sensitivity - Discount sensitivity | 0.60 |
| Price sensitivity - Premium affinity | -0.50 |
| Loyalty - Order frequency | 0.40 |
| Loyalty - Churn propensity | -0.60 |

Observed correlations may differ from latent correlations
due to distribution transformations and clipping.

### 12.4 Validation

- Unique customer identifiers
- Customer population consistency
- Valid numerical ranges
- No missing or non-finite values
- Category preferences summing to one
- Approximate Spearman correlation validation
- Reproducible generation

### 12.5 Data Leakage Prevention

Latent behavioral variables are used exclusively for
synthetic data simulation.

They must not be included in analytical datasets or
machine learning features.

Churn propensity is a relative risk indicator rather
than a calibrated annual churn probability.

### 12.6 Implementation Status

The customer behavior generator is implemented and
integrated with customer acquisition and churn simulation.

Integration with transaction generation remains pending.

Distribution parameters represent synthetic assumptions
rather than empirically validated market behavior.

---

## 13. Data Quality and Business Constraints

The generated datasets must satisfy structural and
commercial consistency requirements.

Core requirements include:

- Unique primary keys
- Valid foreign key relationships
- Valid customer and product references
- Positive product quantities
- Valid discount boundaries
- Non-negative acquisition costs
- Positive wholesale list prices
- Valid transaction dates
- No orders before customer acquisition
- No sales before product availability
- No duplicate products within the same order
- Consistent sales representative assignments
- Consistent financial calculations
- Preservation of historical prices and costs

Financial targets and behavioral averages must be
evaluated separately from mandatory structural constraints.

A valid dataset may deviate from simulation targets,
provided those deviations are measured and documented.

---

## 14. Machine Learning and Data Leakage

Predictive models must use information that would have
been available at the prediction date.

Future transactions must not be included in historical
customer features.

Churn labels must be derived from a clearly defined
future observation period.

Internal simulation variables, such as latent churn
propensity, must not be used directly as model inputs.

Temporal validation should be used where appropriate,
particularly for churn prediction and sales forecasting.

Customers without sufficient future observation time
must be handled according to explicit censoring rules.

Model evaluation on synthetic data does not demonstrate
real-world predictive performance.

## Order Generation Business Rules

### Order Frequency

Annual order counts follow a Negative Binomial distribution.

The expected order count is calculated as:

Expected Orders = Base Channel Frequency × Customer Frequency Factor × Active Year Fraction

| Channel | Annual Frequency | Dispersion |
|---------|-----------------:|-----------:|
| Pharmacies | 6 | 8 |
| E-shops | 18 | 12 |
| Wholesalers | 30 | 20 |
| Retail Chains | 24 | 16 |

Zero annual orders and multiple same-day orders are allowed.

### Temporal Constraints and Seasonality

- Orders cannot precede customer acquisition.
- Orders cannot occur on or after customer churn.
- Acquisition dates are inclusive.
- Churn dates are exclusive.
- Monthly seasonality is adjusted by individual customer sensitivity.
- Seasonality affects order timing, not annual order counts.

### Order Status

| Status | Target |
|--------|-------:|
| Completed | 97% |
| Cancelled | 2% |
| Pending | 1% |

Pending orders are restricted to the final 30 days
of the simulation period.

Only completed orders contribute to realized revenue
and cost of goods sold.

Order statuses represent the final simulation snapshot,
not historical status transitions.

### Payment Method Distribution

| Channel | Bank Transfer | Cash on Delivery | Cheque |
|---------|--------------:|-----------------:|-------:|
| Pharmacies | 60% | 10% | 30% |
| E-shops | 85% | 10% | 5% |
| Wholesalers | 90% | 0% | 10% |
| Retail Chains | 95% | 0% | 5% |

Payment methods are assigned probabilistically and
remain constant throughout each customer's lifecycle.

### Payment Terms

| Channel | Credit Days |
|---------|------------:|
| Pharmacies | 90 |
| E-shops | 30 |
| Wholesalers | 15 |
| Retail Chains | 30 |

Cash on Delivery overrides standard payment terms
with zero credit days.

Payment terms represent contractual credit conditions,
not actual payment settlement dates.

### Validation and Reproducibility

The order generation pipeline validates:

- Schema and primary key integrity.
- Customer references.
- Sales representative assignments.
- Acquisition and churn constraints.
- Chronological order sequencing.
- Order status distribution.
- Pending order eligibility.
- Payment method compatibility.
- Payment terms and customer-level consistency.

Independent random streams are used for order frequency,
order dates, order statuses and payment profiles.

### Limitations

All purchasing and payment distributions are synthetic
business assumptions.

Historical order status transitions and actual payment
settlement dates are not simulated.

Financial calibration is performed during subsequent
order item generation stages.

## Order Items Generation Business Rules

### Basket Size

Basket sizes follow a Negative Binomial distribution,
adjusted by individual customer basket size factors.

| Channel | Mean | Min | Max | Dispersion |
|---------|-----:|----:|----:|-----------:|
| Pharmacies | 15 | 1 | 60 | 10 |
| E-shops | 35 | 5 | 100 | 15 |
| Wholesalers | 70 | 15 | 180 | 25 |
| Retail Chains | 50 | 10 | 150 | 20 |

### Product Popularity

| Group | Products | Initial Weight | Revenue Target |
|-------|---------:|---------------:|---------------:|
| Best Sellers | 40 | 8.0 | 65% |
| Medium Sellers | 60 | 2.0 | 25% |
| Slow Movers | 100 | 0.5 | 10% |

Popularity groups are latent simulation attributes.
Revenue shares are calibration targets, not guaranteed outcomes.

### Product Selection

Products are selected using weighted sampling
without replacement.

Selection probabilities incorporate:

- Product popularity.
- Customer category preferences.
- Premium affinity.
- Price sensitivity.
- Customer loyalty.

Loyalty increases the selection weight of products
from the previous completed order by a factor
of 1 + 2 × loyalty score.

Customer product preferences use base-year prices.

### Quantity Generation

Quantities follow a Shifted Negative Binomial distribution.

| Channel | Mean Quantity | Dispersion |
|---------|--------------:|-----------:|
| Pharmacies | 3 | 5 |
| E-shops | 8 | 8 |
| Wholesalers | 12 | 12 |
| Retail Chains | 12 | 12 |

Quantities are adjusted by customer-specific quantity factors.
The minimum quantity is one unit.

### Historical Prices and Costs

| Year | Price Growth | Cost Growth |
|------|-------------:|------------:|
| 2024 | 3% | 4% |
| 2025 | 2% | 3% |

Annual changes are sampled from bounded normal distributions.

Price growth standard deviation: 2 percentage points.
Cost growth standard deviation: 1.5 percentage points.

Annual price growth bounds: -5% to +10%.
Annual cost growth bounds: -3% to +10%.

Prices and costs remain constant within each calendar year
and are stored as historical transaction snapshots.

### Discount Generation

Discounts follow a bounded Beta distribution.

| Channel | Mean | Min | Max |
|---------|-----:|----:|----:|
| Pharmacies | 15% | 10% | 20% |
| E-shops | 25% | 20% | 30% |
| Wholesalers | 30% | 25% | 35% |
| Retail Chains | 27% | 22% | 32% |

Discount sensitivity adjusts the expected discount
within channel-specific limits.

Beta concentration: 20.
Discount sensitivity strength: 0.6.

### Data Integrity

- Unique order item identifiers.
- Valid order and product references.
- Complete order coverage.
- Unique order-product combinations.
- Positive integer quantities.
- Channel-specific basket and discount constraints.
- Historical price and cost consistency.
- Reproducible generation.

### Numerical Precision

- Unit list prices: 2 decimal places.
- Unit costs: 2 decimal places.
- Discount rates: 4 decimal places.

### Limitations

All distributions and behavioral relationships are synthetic.

Cancelled and pending orders retain their order items,
but only completed orders contribute to realized revenue.

Latent behavioral and popularity attributes must not
be used directly as predictive model features.

Revenue, gross margin and product popularity targets
remain subject to financial calibration.

---

## 15. Outstanding Implementation Decisions

The following decisions remain open:

| Decision | Planned Implementation Stage |
|---|---|
| Order status timing and payment method distributions | Order generation |
| Customer-level payment term variability | Order generation |
| Product selection and quantity distributions | Order item generation |
| Financial rounding conventions | Transaction generation |
| Revenue and margin calibration | Financial calibration |
| Popularity target feasibility | Financial calibration |
| Analytical churn definition | Churn modeling |
| Customer Lifetime Value horizon | CLV modeling |

---

## 16. Reproducibility and Limitations

The simulation uses centralized configuration and a
controlled random seed.

Generated results should be reproducible under equivalent
software versions, configuration, and execution conditions.

All data is synthetic.

The project does not use confidential company information,
real customer records, or proprietary commercial data.

Simulation targets are not guaranteed outcomes.

Generated data must be validated against both technical
constraints and business assumptions.

## Financial Calibration

### Revenue Calibration

Annual revenue is calibrated by adjusting order
frequency factors through an iterative search algorithm.

- Maximum iterations per year: 30
- Revenue tolerance: ±0.5%
- Search range: 0.80–1.50
- Calibration order: chronological

Final frequency factors:

| Year | Factor |
|---|---:|
| 2023 | 1.0262 |
| 2024 | 1.0675 |
| 2025 | 1.1090 |

### Gross Margin Calibration

The annual gross margin target is 25%,
with an acceptable range of 23%–27%.

Final cost adjustment factors:

| Year | Factor |
|---|---:|
| 2023 | 0.9779 |
| 2024 | 0.9703 |
| 2025 | 0.9621 |

Base-year calibrated costs are stored in the product
master. Subsequent annual adjustments are normalized
against the base-year factor to prevent double calibration.

### Financial Constraints

- Only completed orders contribute to realized revenue.
- Product cost ratios remain within base-year limits.
- Annual price and cost growth constraints are preserved.
- Premium products achieve a higher aggregate gross margin.
- Channel-specific discount boundaries are preserved.
- Product revenue concentration approximates 65/25/10.

### Reproducibility and Limitations

Calibration is specific to random seed 42.
Alternative seeds may require recalibration.

The iterative revenue search does not guarantee convergence.
Synthetic financial targets do not represent actual
company performance.