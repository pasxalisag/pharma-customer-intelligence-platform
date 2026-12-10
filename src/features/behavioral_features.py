import pandas as pd

from src.features.sales_data import load_sales_data
from src.features.sales_windows import filter_sales_window


def generate_behavioral_features(sales, snapshot_date):
    snapshot_date = pd.Timestamp(snapshot_date)

    recent = filter_sales_window(
        sales, snapshot_date, 90
    )

    previous = filter_sales_window(
        sales,
        snapshot_date - pd.Timedelta(days=90),
        90,
    )

    recent_metrics = recent.groupby("customer_id").agg(
        recent_revenue=("net_sales", "sum"),
        recent_orders=("order_id", "nunique"),
        recent_units=("quantity", "sum"),
    )

    previous_metrics = previous.groupby("customer_id").agg(
        previous_revenue=("net_sales", "sum"),
        previous_orders=("order_id", "nunique"),
        previous_units=("quantity", "sum"),
    )

    features = recent_metrics.join(
        previous_metrics, how="outer"
    ).fillna(0)

    features["revenue_change_90d"] = (
        features["recent_revenue"]
        - features["previous_revenue"]
    )

    features["order_change_90d"] = (
        features["recent_orders"]
        - features["previous_orders"]
    )

    features["unit_change_90d"] = (
        features["recent_units"]
        - features["previous_units"]
    )

    features = features.reset_index()
    features["snapshot_date"] = snapshot_date

    return features

def integrate_behavioral_features(population, behavioral):
    features = population.merge(
        behavioral,
        on=["customer_id", "snapshot_date"],
        how="left",
        validate="one_to_one",
    )

    feature_columns = behavioral.columns.difference(
        ["customer_id", "snapshot_date"]
    )

    features[feature_columns] = (
        features[feature_columns].fillna(0)
    )

    integer_columns = [
        "recent_orders",
        "previous_orders",
        "recent_units",
        "previous_units",
        "order_change_90d",
        "unit_change_90d",
    ]

    features[integer_columns] = (
        features[integer_columns].astype(int)
    )

    return features

def validate_behavioral_features(features):
    import numpy as np

    assert not features.isna().any().any()

    assert not features.duplicated(
        ["customer_id", "snapshot_date"]
    ).any()

    for metric in ("revenue", "orders", "units"):
        assert (features[f"recent_{metric}"] >= 0).all()
        assert (features[f"previous_{metric}"] >= 0).all()

    for metric, change in (
        ("revenue", "revenue_change_90d"),
        ("orders", "order_change_90d"),
        ("units", "unit_change_90d"),
    ):
        assert np.allclose(
            features[change],
            features[f"recent_{metric}"]
            - features[f"previous_{metric}"],
        )

    print("Behavioral validation passed.")

def generate_behavioral_dataset(sales, population):
    results = []

    for snapshot_date, customers in population.groupby(
        "snapshot_date"
    ):
        behavioral = generate_behavioral_features(
            sales, snapshot_date
        )

        features = integrate_behavioral_features(
            customers[["customer_id", "snapshot_date"]],
            behavioral,
        )

        validate_behavioral_features(features)
        results.append(features)

    return pd.concat(results, ignore_index=True)

if __name__ == "__main__":
    from src.features.customer_population import (
        generate_customer_population,
    )

    sales = load_sales_data()
    population = generate_customer_population()

    features = generate_behavioral_dataset(
        sales, population
    )

    validate_behavioral_features(features)

    print(features.shape)
    print("Missing values:", features.isna().sum().sum())