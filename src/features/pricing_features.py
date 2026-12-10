import pandas as pd

from src.features.sales_data import load_sales_data
from src.features.sales_windows import filter_sales_window


def generate_pricing_features(
    sales, snapshot_date, window_days
):
    window = filter_sales_window(
        sales, snapshot_date, window_days
    ).copy()

    window["premium_sales"] = window["net_sales"].where(
        window["price_tier"] == "Premium", 0
    )

    features = window.groupby("customer_id").agg(
        total_discount=("discount_amount", "sum"),
        gross_sales=("gross_sales", "sum"),
        net_sales=("net_sales", "sum"),
        premium_sales=("premium_sales", "sum"),
    ).reset_index()

    features["weighted_discount_rate"] = (
        features["total_discount"] / features["gross_sales"]
    )

    features["premium_revenue_share"] = (
        features["premium_sales"] / features["net_sales"]
    )

    features = features.drop(
        columns=["gross_sales", "net_sales", "premium_sales"]
    )

    features = features.rename(columns={
        col: f"{col}_{window_days}d"
        for col in features.columns
        if col != "customer_id"
    })

    features["snapshot_date"] = pd.Timestamp(snapshot_date)

    return features

def generate_all_pricing_features(sales, snapshot_date):
    from config.settings import FEATURE_WINDOWS

    result = None

    for days in FEATURE_WINDOWS:
        features = generate_pricing_features(
            sales, snapshot_date, days
        )

        if result is None:
            result = features
        else:
            result = result.merge(
                features,
                on=["customer_id", "snapshot_date"],
                how="outer",
                validate="one_to_one",
            )

    return result

def integrate_pricing_features(population, pricing):
    features = population.merge(
        pricing,
        on=["customer_id", "snapshot_date"],
        how="left",
        validate="one_to_one",
    )

    feature_columns = pricing.columns.difference(
        ["customer_id", "snapshot_date"]
    )

    features[feature_columns] = (
        features[feature_columns].fillna(0)
    )

    return features

def validate_pricing_features(features):
    assert not features.isna().any().any()

    assert not features.duplicated(
        ["customer_id", "snapshot_date"]
    ).any()

    for days in (90, 180, 365):
        assert (
            features[f"total_discount_{days}d"] >= 0
        ).all()

        for metric in (
            "weighted_discount_rate",
            "premium_revenue_share",
        ):
            assert features[f"{metric}_{days}d"].between(
                0, 1
            ).all()

    assert (
        features["total_discount_90d"]
        <= features["total_discount_180d"]
    ).all()

    assert (
        features["total_discount_180d"]
        <= features["total_discount_365d"]
    ).all()

    print("Pricing validation passed.")

def generate_pricing_dataset(sales, population):
    results = []

    for snapshot_date, customers in population.groupby(
        "snapshot_date"
    ):
        pricing = generate_all_pricing_features(
            sales, snapshot_date
        )

        features = integrate_pricing_features(
            customers[["customer_id", "snapshot_date"]],
            pricing,
        )

        validate_pricing_features(features)
        results.append(features)

    return pd.concat(results, ignore_index=True)

if __name__ == "__main__":
    from src.features.customer_population import (
        generate_customer_population,
    )

    sales = load_sales_data()
    population = generate_customer_population()

    features = generate_pricing_dataset(
        sales, population
    )

    validate_pricing_features(features)

    print(features.shape)
    print("Missing values:", features.isna().sum().sum())