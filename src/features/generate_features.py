from src.features.sales_data import load_sales_data
from src.features.customer_population import generate_customer_population
from src.features.customer_profile import generate_customer_profile
from src.features.rfm_features import generate_rfm_dataset
from src.features.purchasing_features import generate_purchasing_dataset
from src.features.profitability_features import generate_profitability_dataset
from src.features.product_features import generate_product_dataset
from src.features.pricing_features import generate_pricing_dataset
from src.features.behavioral_features import generate_behavioral_dataset


def generate_feature_dataset():
    sales = load_sales_data()
    population = generate_customer_population()

    features = generate_customer_profile(population)

    generators = (
        generate_rfm_dataset,
        generate_purchasing_dataset,
        generate_profitability_dataset,
        generate_product_dataset,
        generate_pricing_dataset,
        generate_behavioral_dataset,
    )

    for generator in generators:
        dataset = generator(sales, population)

        features = features.merge(
            dataset,
            on=["customer_id", "snapshot_date"],
            how="left",
            validate="one_to_one",
        )

    return features

def validate_feature_dataset(features):
    import numpy as np

    assert features.shape == (36785, 99)

    assert not features.isna().any().any()

    assert not features.duplicated(
        ["customer_id", "snapshot_date"]
    ).any()

    assert features["snapshot_date"].nunique() == 25

    assert features["customer_id"].nunique() == 1688

    assert features.columns.is_unique

    numeric = features.select_dtypes(include="number")

    assert np.isfinite(numeric.to_numpy()).all()

    print("Unified feature dataset validation passed.")

def export_feature_dataset(features):
    from config.settings import DATA_DIR

    output_dir = DATA_DIR / "features"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "customer_features.csv"

    features.to_csv(output_path, index=False)

    print(f"Features exported to: {output_path}")

def remove_duplicate_features(features):
    return features.drop(columns=[
        "recent_orders",
        "recent_revenue",
        "recent_units",
    ])

def validate_final_dataset(features):
    assert features.shape == (36785, 96)

    assert not features.isna().any().any()

    assert not features.duplicated(
        ["customer_id", "snapshot_date"]
    ).any()

    assert features.columns.is_unique

    assert not {
        "recent_orders",
        "recent_revenue",
        "recent_units",
    }.intersection(features.columns)

    print("Final feature dataset validation passed.")

if __name__ == "__main__":
    features = generate_feature_dataset()

    validate_feature_dataset(features)

    features = remove_duplicate_features(features)

    validate_final_dataset(features)

    export_feature_dataset(features)

    print(features.shape)
    print("Missing values:", features.isna().sum().sum())