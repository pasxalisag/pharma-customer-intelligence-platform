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

N_CUSTOMERS = 1500
N_PRODUCTS = 200
N_SALES_REPS = 15
N_CHANNELS = 4


# ==================================================
# 5. FINANCIAL TARGETS
# ==================================================

AVG_LIST_PRICE = 10.00

TARGET_REVENUE_2025 = 19_493_100

ANNUAL_GROWTH = {
    2024: 0.12,
    2025: 0.15,
}


# ==================================================
# 6. PRODUCT CATEGORIES
# ==================================================

PRODUCT_CATEGORIES = {
    "Vitamins": 32,
    "Minerals": 25,
    "Herbal Supplements": 24,
    "Multivitamins": 20,
    "Digestive Health & Probiotics": 18,
    "Amino Acids & Sports Nutrition": 18,
    "Joint & Bone Health": 15,
    "Omega-3 & Essential Fatty Acids": 12,
    "Immune Support": 10,
    "Sleep & Stress Management": 10,
    "Beauty, Hair, Skin & Nails": 8,
    "Women's Health": 8,
}


# ==================================================
# 7. SALES CHANNEL CONFIGURATION
# ==================================================

CHANNEL_CONFIG = {
    "Pharmacies": {
        "n_customers": 1300,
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
        "n_customers": 120,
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
        "n_customers": 50,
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
        "n_customers": 30,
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
# 8. MONTHLY SEASONALITY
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