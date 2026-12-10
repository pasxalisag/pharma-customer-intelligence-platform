import pandas as pd

from src.features.sales_data import load_sales_data
from src.features.sales_windows import filter_sales_window


def generate_rfm_features(sales, snapshot_date, window_days):
    snapshot_date = pd.Timestamp(snapshot_date)

    window = filter_sales_window(
        sales, snapshot_date, window_days
    )

    rfm = window.groupby("customer_id").agg(
        last_order_date=("order_date", "max"),
        frequency=("order_id", "nunique"),
        monetary=("net_sales", "sum"),
    ).reset_index()

    rfm["recency"] = (
        snapshot_date - rfm["last_order_date"]
    ).dt.days

    rfm = rfm.drop(columns=["last_order_date"])

    rfm = rfm.rename(columns={
        "recency": f"recency_{window_days}d",
        "frequency": f"frequency_{window_days}d",
        "monetary": f"monetary_{window_days}d",
    })

    rfm["snapshot_date"] = snapshot_date

    return rfm

def generate_all_rfm_features(sales, snapshot_date):
    from config.settings import FEATURE_WINDOWS

    result = None

    for days in FEATURE_WINDOWS:
        features = generate_rfm_features(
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

def fill_rfm_missing_values(features):
    from config.settings import FEATURE_WINDOWS

    features = features.copy()

    for days in FEATURE_WINDOWS:
        features[f"frequency_{days}d"] = (
            features[f"frequency_{days}d"]
            .fillna(0)
            .astype(int)
        )

        features[f"monetary_{days}d"] = (
            features[f"monetary_{days}d"]
            .fillna(0)
        )

        features[f"recency_{days}d"] = (
            features[f"recency_{days}d"]
            .fillna(days)
            .astype(int)
        )

    return features

def integrate_rfm_features(population, rfm):
    features = population.merge(
        rfm,
        on=["customer_id", "snapshot_date"],
        how="left",
        validate="one_to_one",
    )
    return fill_rfm_missing_values(features)

def validate_rfm_features(features):
    assert not features.isna().any().any()

    assert not features.duplicated(
        ["customer_id", "snapshot_date"]
    ).any()

    for metric in ("frequency", "monetary"):
        assert (features[f"{metric}_90d"] >= 0).all()

        assert (
            features[f"{metric}_90d"]
            <= features[f"{metric}_180d"]
        ).all()

        assert (
            features[f"{metric}_180d"]
            <= features[f"{metric}_365d"]
        ).all()

    for days in (90, 180, 365):
        assert features[f"recency_{days}d"].between(
            0, days
        ).all()

    print("RFM validation passed.")

def generate_rfm_dataset(sales, population):
    results = []

    for snapshot_date, customers in population.groupby(
        "snapshot_date"
    ):
        rfm = generate_all_rfm_features(
            sales, snapshot_date
        )

        features = integrate_rfm_features(
            customers[["customer_id", "snapshot_date"]],
            rfm,
        )

        validate_rfm_features(features)
        results.append(features)

    return pd.concat(results, ignore_index=True)

if __name__ == "__main__":
    from src.features.customer_population import (
        generate_customer_population,
    )

    sales = load_sales_data()
    population = generate_customer_population()

    features = generate_rfm_dataset(sales, population)

    validate_rfm_features(features)

    print(features.shape)
    print(features.isna().sum())