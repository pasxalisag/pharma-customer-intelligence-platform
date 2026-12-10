
"""Central configuration for the Pharma Customer Intelligence Platform."""

from pathlib import Path
from datetime import date


# ==================================================
# 1. PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"


# ==================================================
# 2. REPRODUCIBILITY
# ==================================================

RANDOM_SEED = 42


# ==================================================
# 3. SIMULATION PERIOD
# ==================================================

START_DATE = date(2023, 1, 1)
END_DATE = date(2025, 12, 31)


# ==================================================
# 4. DATASET DIMENSIONS
# ==================================================

N_PRODUCTS = 200
N_SALES_REPS = 15
N_CHANNELS = 4

N_AREA_SALES_REPS = 12
N_KEY_ACCOUNT_MANAGERS = 3


# ==================================================
# 5. CUSTOMER EVOLUTION
# ==================================================

ACTIVE_CUSTOMER_TARGETS = {
    2023: 1200,
    2024: 1350,
    2025: 1500,
}

CHANNEL_CUSTOMER_TARGETS = {
    2023: {
        "Pharmacies": 1040,
        "E-shops": 96,
        "Wholesalers": 40,
        "Retail Chains": 24,
    },
    2024: {
        "Pharmacies": 1170,
        "E-shops": 108,
        "Wholesalers": 45,
        "Retail Chains": 27,
    },
    2025: {
        "Pharmacies": 1300,
        "E-shops": 120,
        "Wholesalers": 50,
        "Retail Chains": 30,
    },
}


# ==================================================
# 6. FINANCIAL TARGETS
# ==================================================

TARGET_REVENUE_2025 = 19_493_100

ANNUAL_GROWTH = {
    2024: 0.12,
    2025: 0.15,
}

TARGET_REVENUE_2024 = (
    TARGET_REVENUE_2025 / (1 + ANNUAL_GROWTH[2025])
)

TARGET_REVENUE_2023 = (
    TARGET_REVENUE_2024 / (1 + ANNUAL_GROWTH[2024])
)

ANNUAL_REVENUE_TARGETS = {
    2023: round(TARGET_REVENUE_2023, 2),
    2024: round(TARGET_REVENUE_2024, 2),
    2025: TARGET_REVENUE_2025,
}

TARGET_GROSS_MARGIN = 0.25
GROSS_MARGIN_TOLERANCE = 0.02


# ==================================================
# 7. PRODUCT CATEGORIES
# ==================================================

PRODUCT_CATEGORIES = {
    "Vitamins": 40,
    "Minerals": 20,
    "Multivitamins": 20,
    "Omega-3 & Fatty Acids": 5,
    "Probiotics & Digestive Health": 12,
    "Herbal Supplements": 25,
    "Immune Support": 15,
    "Joint & Bone Health": 15,
    "Sports Nutrition": 15,
    "Sleep & Stress Support": 10,
    "Beauty & Hair Health": 15,
    "Specialty Supplements": 8,
}


# ==================================================
# 8. PRODUCT PRICING
# ==================================================

# Base-year wholesale list prices, excluding VAT.
# Each tuple represents (minimum_price, maximum_price).

PRODUCT_PRICE_CONFIG = {
    "Vitamins": {
        "standard_range": (3.00, 15.00),
        "premium_range": (25.00, 32.00),
        "premium_count": 2,
    },
    "Minerals": {
        "standard_range": (3.00, 14.00),
        "premium_range": (30.00, 40.00),
        "premium_count": 2,
    },
    "Multivitamins": {
        "standard_range": (5.00, 20.00),
        "premium_range": (30.00, 38.00),
        "premium_count": 2,
    },
    "Omega-3 & Fatty Acids": {
        "standard_range": (6.00, 22.00),
        "premium_range": (40.00, 45.00),
        "premium_count": 1,
    },
    "Probiotics & Digestive Health": {
        "standard_range": (5.00, 18.00),
        "premium_range": (30.00, 40.00),
        "premium_count": 1,
    },
    "Herbal Supplements": {
        "standard_range": (4.00, 17.00),
        "premium_range": (28.00, 35.00),
        "premium_count": 2,
    },
    "Immune Support": {
        "standard_range": (3.00, 16.00),
        "premium_range": (25.00, 30.00),
        "premium_count": 1,
    },
    "Joint & Bone Health": {
        "standard_range": (5.00, 20.00),
        "premium_range": (35.00, 45.00),
        "premium_count": 1,
    },
    "Sports Nutrition": {
        "standard_range": (5.00, 25.00),
        "premium_range": (40.00, 55.00),
        "premium_count": 1,
    },
    "Sleep & Stress Support": {
        "standard_range": (4.00, 16.00),
        "premium_range": (25.00, 32.00),
        "premium_count": 1,
    },
    "Beauty & Hair Health": {
        "standard_range": (5.00, 20.00),
        "premium_range": (30.00, 40.00),
        "premium_count": 1,
    },
    "Specialty Supplements": {
        "standard_range": (6.00, 25.00),
        "premium_range": (40.00, 50.00),
        "premium_count": 1,
    },
}

N_PREMIUM_PRODUCTS = sum(
    config["premium_count"]
    for config in PRODUCT_PRICE_CONFIG.values()
)

N_STANDARD_PRODUCTS = N_PRODUCTS - N_PREMIUM_PRODUCTS


# ==================================================
# 9. PRODUCT POPULARITY
# ==================================================

PRODUCT_POPULARITY_CONFIG = {
    "Best Sellers": {
        "product_share": 0.20,
        "target_revenue_share": 0.65,
    },
    "Medium Sellers": {
        "product_share": 0.30,
        "target_revenue_share": 0.25,
    },
    "Slow Movers": {
        "product_share": 0.50,
        "target_revenue_share": 0.10,
    },
}


# ==================================================
# 10. PRODUCT COST CONFIGURATION
# ==================================================

# Initial acquisition cost as a proportion
# of the wholesale list price.

PRODUCT_COST_CONFIG = {
    "Standard": {
        "min_cost_ratio": 0.50,
        "max_cost_ratio": 0.65,
        "mean_cost_ratio": 0.57,
    },
    "Premium": {
        "min_cost_ratio": 0.45,
        "max_cost_ratio": 0.60,
        "mean_cost_ratio": 0.52,
    },
}


# ==================================================
# 11. ANNUAL PRICE AND COST CHANGES
# ==================================================

ANNUAL_PRICE_GROWTH = {
    2024: 0.03,
    2025: 0.02,
}

ANNUAL_COST_GROWTH = {
    2024: 0.04,
    2025: 0.03,
}


# ==================================================
# 12. SALES CHANNEL CONFIGURATION
# ==================================================

CHANNEL_CONFIG = {
    "Pharmacies": {
        "annual_order_frequency": 6,
        "avg_skus_per_order": 15,
        "min_skus_per_order": 1,
        "max_skus_per_order": 60,
        "avg_quantity_per_sku": 3,
        "avg_discount": 0.15,
        "min_discount": 0.10,
        "max_discount": 0.20,
        "annual_churn_rate": 0.05,
    },
    "E-shops": {
        "annual_order_frequency": 18,
        "avg_skus_per_order": 35,
        "min_skus_per_order": 5,
        "max_skus_per_order": 100,
        "avg_quantity_per_sku": 8,
        "avg_discount": 0.25,
        "min_discount": 0.20,
        "max_discount": 0.30,
        "annual_churn_rate": 0.07,
    },
    "Wholesalers": {
        "annual_order_frequency": 30,
        "avg_skus_per_order": 70,
        "min_skus_per_order": 15,
        "max_skus_per_order": 180,
        "avg_quantity_per_sku": 12,
        "avg_discount": 0.30,
        "min_discount": 0.25,
        "max_discount": 0.35,
        "annual_churn_rate": 0.04,
    },
    "Retail Chains": {
        "annual_order_frequency": 24,
        "avg_skus_per_order": 50,
        "min_skus_per_order": 10,
        "max_skus_per_order": 150,
        "avg_quantity_per_sku": 12,
        "avg_discount": 0.27,
        "min_discount": 0.22,
        "max_discount": 0.32,
        "annual_churn_rate": 0.05,
    },
}


# ==================================================
# 13. GEOGRAPHIC DISTRIBUTION
# ==================================================



# ==================================================
# 14. SALES TERRITORIES
# ==================================================

AREA_SALES_TERRITORIES = {
    "SR001": {
        "territory": "Attica - Central",
        "regions": ["Attica"],
    },
    "SR002": {
        "territory": "Attica - North",
        "regions": ["Attica"],
    },
    "SR003": {
        "territory": "Attica - South",
        "regions": ["Attica"],
    },
    "SR004": {
        "territory": "Attica - West",
        "regions": ["Attica"],
    },
    "SR005": {
        "territory": "Attica - East",
        "regions": ["Attica"],
    },
    "SR006": {
        "territory": "Central Macedonia A",
        "regions": ["Central Macedonia"],
    },
    "SR007": {
        "territory": "Central and Western Macedonia",
        "regions": [
            "Central Macedonia",
            "Western Macedonia",
        ],
    },
    "SR008": {
        "territory": "Thessaly and Central Greece",
        "regions": [
            "Thessaly",
            "Central Greece",
        ],
    },
    "SR009": {
        "territory": "Peloponnese",
        "regions": ["Peloponnese"],
    },
    "SR010": {
        "territory": "Western Greece, Epirus and Ionian Islands",
        "regions": [
            "Western Greece",
            "Epirus",
            "Ionian Islands",
        ],
    },
    "SR011": {
        "territory": "Crete and South Aegean",
        "regions": [
            "Crete",
            "South Aegean",
        ],
    },
    "SR012": {
        "territory": "Eastern Macedonia, Thrace and North Aegean",
        "regions": [
            "Eastern Macedonia and Thrace",
            "North Aegean",
        ],
    },
}

KEY_ACCOUNT_ASSIGNMENTS = {
    "SR013": "E-shops",
    "SR014": "Wholesalers",
    "SR015": "Retail Chains",
}


# ==================================================
# 15. MONTHLY SEASONALITY
# ==================================================

MONTHLY_SEASONALITY = {
    1: 1.10,
    2: 1.00,
    3: 1.05,
    4: 0.95,
    5: 1.05,
    6: 0.95,
    7: 1.05,
    8: 0.50,
    9: 1.20,
    10: 1.15,
    11: 1.15,
    12: 0.90,
}

SEASONALITY_MEAN = (
    sum(MONTHLY_SEASONALITY.values())
    / len(MONTHLY_SEASONALITY)
)

NORMALIZED_MONTHLY_SEASONALITY = {
    month: factor / SEASONALITY_MEAN
    for month, factor in MONTHLY_SEASONALITY.items()
}



# ==================================================
# 16. ORDER STATUS CONFIGURATION
# ==================================================

ORDER_STATUS_DISTRIBUTION = {
    "Completed": 0.97,
    "Cancelled": 0.02,
    "Pending": 0.01,
}

REVENUE_ELIGIBLE_STATUSES = ("Completed",)


# ==================================================
# 17. PAYMENT TERMS
# ==================================================

CHANNEL_PAYMENT_TERMS = {
    "Pharmacies": 90,
    "E-shops": 30,
    "Wholesalers": 15,
    "Retail Chains": 30,
}


# ==================================================
# 18. PAYMENT METHODS
# ==================================================

PAYMENT_METHODS = (
    "Bank Transfer",
    "Cash on Delivery",
    "Cheque",
)

PAYMENT_TERMS_OVERRIDES = {
    "Cash on Delivery": 0,
}

# ============================================================
# 19. Synthetic Identity Configuration
# ============================================================

FAKER_LOCALE = "el_GR"

NAME_TRANSLITERATION_ENABLED = True


# ============================================================
# 20. Sales Representatives Generation Configuration
# ============================================================

SALES_REP_GENDER_COUNTS = {
    "Male": 13,
    "Female": 2,
}

SALES_REP_HIRE_DATE_MIN = date(2015, 1, 1)
SALES_REP_HIRE_DATE_MAX = date(2022, 12, 31)

SALES_REP_IS_ACTIVE = True

SALES_REP_ROLE_AREA = "Area Sales Representative"
SALES_REP_ROLE_KAM = "Key Account Manager"
# ============================================================
# 21. Product Generation Configuration
# ============================================================

PRODUCT_LAUNCH_DATE_MIN = date(2015, 1, 1)
PRODUCT_LAUNCH_DATE_MAX = date(2022, 12, 31)

PRODUCT_IS_ACTIVE = True

PRODUCT_PRICE_BETA_ALPHA = 2.0
PRODUCT_PRICE_BETA_BETA = 5.0

PRODUCT_COST_BETA_CONCENTRATION = 10.0

PRODUCT_SKU_PREFIX = "SKU"
PRODUCT_SKU_DIGITS = 4

# ============================================================
# 22. Customer Generation Configuration
# ============================================================

INITIAL_CUSTOMER_COUNT = 1100

INITIAL_CHANNEL_CUSTOMER_COUNTS = {
    "Pharmacies": 953,
    "E-shops": 88,
    "Wholesalers": 37,
    "Retail Chains": 22,
}

INITIAL_CUSTOMER_ACQUISITION_DATE_MIN = date(2015, 1, 1)
INITIAL_CUSTOMER_ACQUISITION_DATE_MAX = date(2022, 12, 31)

CUSTOMER_NAME_TRANSLITERATION_ENABLED = True

# ============================================================
# 23. Customer Behavioral Configuration
# ============================================================

CUSTOMER_BEHAVIOR_CONFIG = {
    "order_frequency_factor": {
        "distribution": "lognormal",
        "sigma": 0.35,
        "min": 0.30,
        "max": 2.50,
    },
    "basket_size_factor": {
        "distribution": "lognormal",
        "sigma": 0.30,
        "min": 0.40,
        "max": 2.00,
    },
    "quantity_factor": {
        "distribution": "lognormal",
        "sigma": 0.40,
        "min": 0.30,
        "max": 3.00,
    },
    "price_sensitivity": {
        "distribution": "beta",
        "alpha": 3.0,
        "beta": 2.0,
    },
    "discount_sensitivity": {
        "distribution": "beta",
        "alpha": 3.0,
        "beta": 2.0,
    },
    "premium_affinity": {
        "distribution": "beta",
        "alpha": 2.0,
        "beta": 5.0,
    },
    "seasonality_sensitivity": {
        "distribution": "beta",
        "alpha": 2.0,
        "beta": 2.0,
    },
    "loyalty_score": {
        "distribution": "beta",
        "alpha": 5.0,
        "beta": 2.0,
    },
    "churn_propensity": {
        "distribution": "beta",
        "alpha": 2.0,
        "beta": 8.0,
    },
}

CATEGORY_PREFERENCE_CONCENTRATION = 0.8

CUSTOMER_BEHAVIOR_CORRELATIONS = {
    ("order_frequency_factor", "basket_size_factor"): 0.30,
    ("basket_size_factor", "quantity_factor"): 0.40,
    ("price_sensitivity", "discount_sensitivity"): 0.60,
    ("price_sensitivity", "premium_affinity"): -0.50,
    ("loyalty_score", "order_frequency_factor"): 0.40,
    ("loyalty_score", "churn_propensity"): -0.60,
}

# ============================================================
# 24. Customer Acquisition and Churn Configuration
# ============================================================

CHURN_SELECTION_METHOD = "weighted"

CHURN_PROPENSITY_POWER = 1.5

CHURN_MIN_WEIGHT = 0.01

CHURN_ELIGIBLE_NEW_CUSTOMERS = False

ACQUISITION_DATE_DISTRIBUTION = "uniform"

CHURN_DATE_DISTRIBUTION = "uniform"

ENFORCE_FINAL_REGION_CHANNEL_TARGETS = True


# ============================================================
# Order Generation Configuration
# ============================================================

ORDER_FREQUENCY_DISTRIBUTION = "negative_binomial"

ORDER_FREQUENCY_DISPERSION = {
    "Pharmacies": 8.0,
    "E-shops": 12.0,
    "Wholesalers": 20.0,
    "Retail Chains": 16.0,
}

ORDER_EXPOSURE_ADJUSTMENT = True

ORDER_SEASONALITY_ENABLED = True

ORDER_ALLOW_SAME_DAY = True

ORDER_MIN_COUNT = 0

ORDER_PENDING_WINDOW_DAYS = 30


CHANNEL_PAYMENT_METHOD_DISTRIBUTION = {
    "Pharmacies": {
        "Bank Transfer": 0.60,
        "Cash on Delivery": 0.10,
        "Cheque": 0.30,
    },
    "E-shops": {
        "Bank Transfer": 0.85,
        "Cash on Delivery": 0.10,
        "Cheque": 0.05,
    },
    "Wholesalers": {
        "Bank Transfer": 0.90,
        "Cash on Delivery": 0.00,
        "Cheque": 0.10,
    },
    "Retail Chains": {
        "Bank Transfer": 0.95,
        "Cash on Delivery": 0.00,
        "Cheque": 0.05,
    },
}

# ============================================================
# Order Items Generation Configuration
# ============================================================

BASKET_SIZE_DISTRIBUTION = "negative_binomial"

BASKET_SIZE_DISPERSION = {
    "Pharmacies": 10.0,
    "E-shops": 15.0,
    "Wholesalers": 25.0,
    "Retail Chains": 20.0,
}

QUANTITY_DISTRIBUTION = "negative_binomial"

QUANTITY_DISPERSION = {
    "Pharmacies": 5.0,
    "E-shops": 8.0,
    "Wholesalers": 12.0,
    "Retail Chains": 12.0,
}

MIN_QUANTITY_PER_SKU = 1

PRODUCT_SELECTION_WITH_REPLACEMENT = False

PRODUCT_POPULARITY_WEIGHTS = {
    "Best Sellers": 24.0,
    "Medium Sellers": 1.5,
    "Slow Movers": 0.3,
}

PRODUCT_PREFERENCE_ENABLED = True

HISTORICAL_PRICING_ENABLED = True

HISTORICAL_COST_ENABLED = True

PRICE_DECIMAL_PLACES = 2

COST_DECIMAL_PLACES = 2

DISCOUNT_DECIMAL_PLACES = 4

PRODUCT_CATEGORY_PREFERENCE_FLOOR = 0.02

PRODUCT_CATEGORY_PREFERENCE_POWER = 0.75

PRODUCT_PREMIUM_AFFINITY_STRENGTH = 1.0

PRODUCT_PRICE_SENSITIVITY_STRENGTH = 0.75

PRODUCT_LOYALTY_STRENGTH = 2.0

ANNUAL_PRICE_GROWTH_STD = 0.02

ANNUAL_COST_GROWTH_STD = 0.015

MIN_ANNUAL_PRICE_GROWTH = -0.05

MAX_ANNUAL_PRICE_GROWTH = 0.10

MIN_ANNUAL_COST_GROWTH = -0.03

MAX_ANNUAL_COST_GROWTH = 0.10

DISCOUNT_BETA_CONCENTRATION = 20.0

DISCOUNT_SENSITIVITY_STRENGTH = 0.6

DISCOUNT_SENSITIVITY_CENTER = {
    "Pharmacies": 0.6134,
    "E-shops": 0.5852,
    "Wholesalers": 0.6454,
    "Retail Chains": 0.6017,
}

ANNUAL_ORDER_FREQUENCY_FACTORS = {
    2023: 1.0262,
    2024: 1.0675,
    2025: 1.1090,
}

ANNUAL_PRICE_CALIBRATION_FACTORS = {
    2023: 1.0,
    2024: 1.0,
    2025: 1.0,
}

REVENUE_CALIBRATION_TOLERANCE = 0.005

# Automated revenue calibration

REVENUE_CALIBRATION_MIN_FACTOR = 0.80
REVENUE_CALIBRATION_MAX_FACTOR = 1.50
REVENUE_CALIBRATION_MAX_ITERATIONS = 30
REVENUE_CALIBRATION_FACTOR_DECIMALS = 4

# Annual cost calibration
ANNUAL_COST_CALIBRATION_FACTORS = {
    2023: 0.9779,
    2024: 0.9703,
    2025: 0.9621,
}

# Feature Engineering
FEATURE_WINDOWS = (90, 180, 365)

SNAPSHOT_START_DATE = date(2023, 12, 31)
SNAPSHOT_END_DATE = date(2025, 12, 31)

SNAPSHOT_FREQUENCY = "ME"