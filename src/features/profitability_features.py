import pandas as pd

from src.features.sales_data import load_sales_data
from src.features.sales_windows import filter_sales_window


def generate_profitability_features(
    sales, snapshot_date, window_days
):
    window = filter_sales_window(
        sales, snapshot_date, window_days
    )

    features = window.groupby("customer_id").agg(
        total_cogs=("cogs", "sum"),
        gross_profit=("gross_profit", "sum"),
        net_sales=("net_sales", "sum"),
        total_orders=("order_id", "nunique"),
    ).reset_index()

    features["gross_margin_pct"] = (
        features["gross_profit"] / features["net_sales"] * 100
    )

    features["average_profit_per_order"] = (
        features["gross_profit"] / features["total_orders"]
    )

    features = features.drop(
        columns=["net_sales", "total_orders"]
    )

    features = features.rename(columns={
        col: f"{col}_{window_days}d"
        for col in features.columns
        if col != "customer_id"
    })

    features["snapshot_date"] = pd.Timestamp(snapshot_date)

    return features

def generate_all_profitability_features(sales, snapshot_date):
    from config.settings import FEATURE_WINDOWS

    result = None

    for days in FEATURE_WINDOWS:
        features = generate_profitability_features(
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

def integrate_profitability_features(population, profitability):
    features = population.merge(
        profitability,
        on=["customer_id", "snapshot_date"],
        how="left",
        validate="one_to_one",
    )

    feature_columns = profitability.columns.difference(
        ["customer_id", "snapshot_date"]
    )

    features[feature_columns] = (
        features[feature_columns].fillna(0)
    )

    return features

def validate_profitability_features(features):
    assert not features.isna().any().any()

    assert not features.duplicated(
        ["customer_id", "snapshot_date"]
    ).any()

    for days in (90, 180, 365):
        assert (features[f"total_cogs_{days}d"] >= 0).all()

        assert (
            features[f"gross_margin_pct_{days}d"] <= 100
        ).all()

    assert (
        features["total_cogs_90d"]
        <= features["total_cogs_180d"]
    ).all()

    assert (
        features["total_cogs_180d"]
        <= features["total_cogs_365d"]
    ).all()

    print("Profitability validation passed.")

def generate_profitability_dataset(sales, population):
    results = []

    for snapshot_date, customers in population.groupby(
        "snapshot_date"
    ):
        profitability = generate_all_profitability_features(
            sales, snapshot_date
        )

        features = integrate_profitability_features(
            customers[["customer_id", "snapshot_date"]],
            profitability,
        )

        validate_profitability_features(features)
        results.append(features)

    return pd.concat(results, ignore_index=True)

if __name__ == "__main__":
    from src.features.customer_population import (
        generate_customer_population,
    )

    sales = load_sales_data()
    population = generate_customer_population()

    features = generate_profitability_dataset(
        sales, population
    )

    validate_profitability_features(features)

    print(features.shape)
    print(features.isna().sum())