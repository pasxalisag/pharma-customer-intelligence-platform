import pandas as pd

from src.features.sales_data import load_sales_data
from src.features.sales_windows import filter_sales_window


def generate_purchasing_features(
    sales, snapshot_date, window_days
):
    window = filter_sales_window(
        sales, snapshot_date, window_days
    )

    features = window.groupby("customer_id").agg(
        total_orders=("order_id", "nunique"),
        total_units=("quantity", "sum"),
        total_lines=("order_item_id", "count"),
        net_sales=("net_sales", "sum"),
    ).reset_index()

    features["average_order_value"] = (
        features["net_sales"] / features["total_orders"]
    )

    features["average_units_per_order"] = (
        features["total_units"] / features["total_orders"]
    )

    features["average_skus_per_order"] = (
        features["total_lines"] / features["total_orders"]
    )

    features = features.drop(
        columns=["total_orders", "total_lines", "net_sales"]
    )

    features = features.rename(columns={
        col: f"{col}_{window_days}d"
        for col in features.columns
        if col != "customer_id"
    })

    features["snapshot_date"] = pd.Timestamp(snapshot_date)

    return features

def generate_all_purchasing_features(sales, snapshot_date):
    from config.settings import FEATURE_WINDOWS

    result = None

    for days in FEATURE_WINDOWS:
        features = generate_purchasing_features(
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

def integrate_purchasing_features(population, purchasing):
    features = population.merge(
        purchasing,
        on=["customer_id", "snapshot_date"],
        how="left",
        validate="one_to_one",
    )

    feature_columns = purchasing.columns.difference(
        ["customer_id", "snapshot_date"]
    )

    features[feature_columns] = (
        features[feature_columns].fillna(0)
    )

    for days in (90, 180, 365):
        column = f"total_units_{days}d"
        features[column] = features[column].astype(int)

    return features

def validate_purchasing_features(features):
    assert not features.isna().any().any()

    assert not features.duplicated(
        ["customer_id", "snapshot_date"]
    ).any()

    for days in (90, 180, 365):
        for metric in (
            "total_units",
            "average_order_value",
            "average_units_per_order",
            "average_skus_per_order",
        ):
            assert (features[f"{metric}_{days}d"] >= 0).all()

    assert (
        features["total_units_90d"]
        <= features["total_units_180d"]
    ).all()

    assert (
        features["total_units_180d"]
        <= features["total_units_365d"]
    ).all()

    print("Purchasing validation passed.")

def generate_purchasing_dataset(sales, population):
    results = []

    for snapshot_date, customers in population.groupby(
        "snapshot_date"
    ):
        purchasing = generate_all_purchasing_features(
            sales, snapshot_date
        )

        features = integrate_purchasing_features(
            customers[["customer_id", "snapshot_date"]],
            purchasing,
        )

        validate_purchasing_features(features)
        results.append(features)

    return pd.concat(results, ignore_index=True)

if __name__ == "__main__":
    from src.features.customer_population import (
        generate_customer_population,
    )

    sales = load_sales_data()
    population = generate_customer_population()

    features = generate_purchasing_dataset(
        sales, population
    )

    validate_purchasing_features(features)

    print(features.shape)
    print(features.isna().sum())