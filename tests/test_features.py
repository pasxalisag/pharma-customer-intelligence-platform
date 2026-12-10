from datetime import date

import pandas as pd

from src.features.generate_snapshots import generate_snapshot_dates
from src.features.sales_windows import filter_sales_window


def test_snapshot_count():
    assert len(generate_snapshot_dates()) == 25


def test_snapshot_boundaries():
    snapshots = generate_snapshot_dates()

    assert snapshots[0] == date(2023, 12, 31)
    assert snapshots[-1] == date(2025, 12, 31)


def test_snapshot_uniqueness():
    snapshots = generate_snapshot_dates()

    assert len(snapshots) == len(set(snapshots))


def test_sales_window_boundaries():
    sales = pd.DataFrame({
        "order_date": pd.to_datetime([
            "2024-10-02",
            "2024-10-03",
            "2024-12-31",
            "2025-01-01",
        ])
    })

    window = filter_sales_window(
        sales, "2024-12-31", 90
    )

    assert len(window) == 2

    assert window["order_date"].min() == pd.Timestamp(
        "2024-10-03"
    )

    assert window["order_date"].max() == pd.Timestamp(
        "2024-12-31"
    )

def test_rfm_calculation():
    from src.features.rfm_features import generate_rfm_features

    sales = pd.DataFrame({
        "customer_id": [1, 1, 1, 1],
        "order_id": [101, 101, 102, 103],
        "order_date": pd.to_datetime([
            "2024-12-01",
            "2024-12-01",
            "2024-12-21",
            "2025-01-01",
        ]),
        "net_sales": [100, 50, 200, 500],
    })

    result = generate_rfm_features(
        sales, "2024-12-31", 90
    ).iloc[0]

    assert result["frequency_90d"] == 2
    assert result["monetary_90d"] == 350
    assert result["recency_90d"] == 10

def test_purchasing_calculation():
    from src.features.purchasing_features import (
        generate_purchasing_features,
    )

    sales = pd.DataFrame({
        "customer_id": [1, 1, 1],
        "order_id": [101, 101, 102],
        "order_item_id": [1, 2, 3],
        "order_date": pd.to_datetime([
            "2024-12-01",
            "2024-12-01",
            "2024-12-21",
        ]),
        "quantity": [2, 3, 5],
        "net_sales": [100, 50, 200],
    })

    result = generate_purchasing_features(
        sales, "2024-12-31", 90
    ).iloc[0]

    assert result["total_units_90d"] == 10
    assert result["average_order_value_90d"] == 175
    assert result["average_units_per_order_90d"] == 5
    assert result["average_skus_per_order_90d"] == 1.5

def test_profitability_calculation():
    from src.features.profitability_features import (
        generate_profitability_features,
    )

    sales = pd.DataFrame({
        "customer_id": [1, 1, 1],
        "order_id": [101, 101, 102],
        "order_date": pd.to_datetime([
            "2024-12-01",
            "2024-12-01",
            "2024-12-21",
        ]),
        "net_sales": [100, 50, 200],
        "cogs": [70, 30, 140],
        "gross_profit": [30, 20, 60],
    })

    result = generate_profitability_features(
        sales, "2024-12-31", 90
    ).iloc[0]

    assert result["total_cogs_90d"] == 240
    assert result["gross_profit_90d"] == 110
    assert round(result["gross_margin_pct_90d"], 2) == 31.43
    assert result["average_profit_per_order_90d"] == 55

def test_product_calculation():
    from src.features.product_features import (
        generate_product_features,
        generate_category_preferences,
    )

    sales = pd.DataFrame({
        "customer_id": [1, 1, 1],
        "product_id": [101, 101, 102],
        "category": ["Vitamins", "Vitamins", "Minerals"],
        "order_date": pd.to_datetime([
            "2024-12-01",
            "2024-12-10",
            "2024-12-21",
        ]),
        "net_sales": [100, 50, 150],
    })

    diversity = generate_product_features(
        sales, "2024-12-31", 90
    ).iloc[0]

    preferences = generate_category_preferences(
        sales, "2024-12-31", 90
    ).iloc[0]

    assert diversity["unique_products_90d"] == 2
    assert diversity["unique_categories_90d"] == 2

    assert preferences["category_share_vitamins_90d"] == 0.5
    assert preferences["category_share_minerals_90d"] == 0.5

def test_pricing_calculation():
    from src.features.pricing_features import (
        generate_pricing_features,
    )

    sales = pd.DataFrame({
        "customer_id": [1, 1],
        "order_date": pd.to_datetime([
            "2024-12-01",
            "2024-12-21",
        ]),
        "gross_sales": [100, 200],
        "discount_amount": [10, 40],
        "net_sales": [90, 160],
        "price_tier": ["Standard", "Premium"],
    })

    result = generate_pricing_features(
        sales, "2024-12-31", 90
    ).iloc[0]

    assert result["total_discount_90d"] == 50
    assert round(result["weighted_discount_rate_90d"], 4) == 0.1667
    assert result["premium_revenue_share_90d"] == 0.64

def test_behavioral_calculation():
    from src.features.behavioral_features import (
        generate_behavioral_features,
    )

    sales = pd.DataFrame({
        "customer_id": [1, 1, 1],
        "order_id": [101, 102, 103],
        "order_date": pd.to_datetime([
            "2024-08-15",
            "2024-11-15",
            "2024-12-15",
        ]),
        "net_sales": [100, 150, 200],
        "quantity": [5, 8, 12],
    })

    result = generate_behavioral_features(
        sales, "2024-12-31"
    ).iloc[0]

    assert result["recent_revenue"] == 350
    assert result["previous_revenue"] == 100
    assert result["revenue_change_90d"] == 250
    assert result["order_change_90d"] == 1
    assert result["unit_change_90d"] == 15

def test_rfm_missing_customer():
    from src.features.rfm_features import (
        integrate_rfm_features,
    )

    population = pd.DataFrame({
        "customer_id": [1, 2],
        "snapshot_date": pd.to_datetime([
            "2024-12-31", "2024-12-31"
        ]),
    })

    rfm = population.iloc[[0]].copy()

    for days in (90, 180, 365):
        rfm[f"frequency_{days}d"] = 1
        rfm[f"monetary_{days}d"] = 100
        rfm[f"recency_{days}d"] = 10

    result = integrate_rfm_features(population, rfm)

    assert len(result) == 2
    assert not result.isna().any().any()

    customer = result.loc[result["customer_id"] == 2].iloc[0]

    for days in (90, 180, 365):
        assert customer[f"frequency_{days}d"] == 0
        assert customer[f"monetary_{days}d"] == 0
        assert customer[f"recency_{days}d"] == days