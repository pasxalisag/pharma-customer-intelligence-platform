import pandas as pd

from src.features.sales_data import load_sales_data
from src.features.sales_windows import filter_sales_window


def generate_product_features(
    sales, snapshot_date, window_days
):
    window = filter_sales_window(
        sales, snapshot_date, window_days
    )

    features = window.groupby("customer_id").agg(
        unique_products=("product_id", "nunique"),
        unique_categories=("category", "nunique"),
    ).reset_index()

    features = features.rename(columns={
        col: f"{col}_{window_days}d"
        for col in features.columns
        if col != "customer_id"
    })

    features["snapshot_date"] = pd.Timestamp(snapshot_date)

    return features

def generate_category_preferences(
    sales, snapshot_date, window_days
):
    from config.settings import PRODUCT_CATEGORIES

    window = filter_sales_window(
        sales, snapshot_date, window_days
    )

    preferences = window.pivot_table(
        index="customer_id",
        columns="category",
        values="net_sales",
        aggfunc="sum",
        fill_value=0,
    )

    preferences = preferences.reindex(
        columns=list(PRODUCT_CATEGORIES),
        fill_value=0,
    )

    preferences = preferences.div(
        preferences.sum(axis=1),
        axis=0,
    ).fillna(0)

    preferences.columns = [
        f"category_share_{col.lower().replace(' ', '_').replace('&', 'and').replace('-', '_')}_{window_days}d"
        for col in preferences.columns
    ]

    preferences = preferences.reset_index()
    preferences["snapshot_date"] = pd.Timestamp(snapshot_date)

    return preferences

def generate_combined_product_features(
    sales, snapshot_date, window_days
):
    diversity = generate_product_features(
        sales, snapshot_date, window_days
    )

    preferences = generate_category_preferences(
        sales, snapshot_date, window_days
    )

    return diversity.merge(
        preferences,
        on=["customer_id", "snapshot_date"],
        how="inner",
        validate="one_to_one",
    )

def generate_all_product_features(sales, snapshot_date):
    from config.settings import FEATURE_WINDOWS

    result = None

    for days in FEATURE_WINDOWS:
        features = generate_combined_product_features(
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

def integrate_product_features(population, products):
    features = population.merge(
        products,
        on=["customer_id", "snapshot_date"],
        how="left",
        validate="one_to_one",
    )

    feature_columns = products.columns.difference(
        ["customer_id", "snapshot_date"]
    )

    features[feature_columns] = (
        features[feature_columns].fillna(0)
    )

    for days in (90, 180, 365):
        for metric in ("unique_products", "unique_categories"):
            column = f"{metric}_{days}d"
            features[column] = features[column].astype(int)

    return features

def validate_product_features(features):
    import numpy as np
    from config.settings import N_PRODUCTS, PRODUCT_CATEGORIES

    assert not features.isna().any().any()

    assert not features.duplicated(
        ["customer_id", "snapshot_date"]
    ).any()

    for days in (90, 180, 365):
        assert features[f"unique_products_{days}d"].between(
            0, N_PRODUCTS
        ).all()

        assert features[f"unique_categories_{days}d"].between(
            0, len(PRODUCT_CATEGORIES)
        ).all()

        share_columns = [
            col for col in features.columns
            if col.startswith("category_share_")
            and col.endswith(f"_{days}d")
        ]

        shares = features[share_columns]

        assert ((shares >= 0) & (shares <= 1)).all().all()

        expected = (
            features[f"unique_products_{days}d"] > 0
        ).astype(int)

        assert np.allclose(shares.sum(axis=1), expected)

    for metric in ("unique_products", "unique_categories"):
        assert (
            features[f"{metric}_90d"]
            <= features[f"{metric}_180d"]
        ).all()

        assert (
            features[f"{metric}_180d"]
            <= features[f"{metric}_365d"]
        ).all()

    print("Product validation passed.")

def generate_product_dataset(sales, population):
    results = []

    for snapshot_date, customers in population.groupby(
        "snapshot_date"
    ):
        products = generate_all_product_features(
            sales, snapshot_date
        )

        features = integrate_product_features(
            customers[["customer_id", "snapshot_date"]],
            products,
        )

        validate_product_features(features)
        results.append(features)

    return pd.concat(results, ignore_index=True)

if __name__ == "__main__":
    from src.features.customer_population import (
        generate_customer_population,
    )

    sales = load_sales_data()
    population = generate_customer_population()

    features = generate_product_dataset(
        sales, population
    )

    validate_product_features(features)

    print(features.shape)
    print("Missing values:", features.isna().sum().sum())