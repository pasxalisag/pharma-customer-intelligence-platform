
"""Generate correlated latent customer behavioral profiles."""

import numpy as np
import pandas as pd
from pathlib import Path

from scipy.stats import norm, beta, lognorm

from config.settings import (
    RANDOM_SEED,
    CUSTOMER_BEHAVIOR_CONFIG,
    CUSTOMER_BEHAVIOR_CORRELATIONS,
    RAW_DATA_DIR,
    CATEGORY_PREFERENCE_CONCENTRATION,
    PRODUCT_CATEGORIES,
)

from src.data_generation.generate_customers import (
    generate_customers,
)


def build_correlation_matrix() -> np.ndarray:
    """Construct the latent Gaussian correlation matrix."""

    variables = list(CUSTOMER_BEHAVIOR_CONFIG)

    matrix = np.eye(len(variables))

    for (first, second), correlation in (
        CUSTOMER_BEHAVIOR_CORRELATIONS.items()
    ):
        i = variables.index(first)
        j = variables.index(second)

        matrix[i, j] = correlation
        matrix[j, i] = correlation

    if np.linalg.eigvalsh(matrix).min() <= 0:
        raise ValueError(
            "Correlation matrix is not positive definite."
        )

    return matrix


def transform_distribution(
    probabilities: np.ndarray,
    config: dict,
) -> np.ndarray:
    """Transform probabilities into the required distribution."""

    probabilities = np.clip(
        probabilities, 1e-10, 1 - 1e-10
    )

    distribution = config["distribution"]

    if distribution == "lognormal":
        sigma = config["sigma"]

        values = lognorm.ppf(
            probabilities,
            s=sigma,
            scale=np.exp(-sigma**2 / 2),
        )

        return np.clip(
            values,
            config["min"],
            config["max"],
        )

    if distribution == "beta":
        return beta.ppf(
            probabilities,
            config["alpha"],
            config["beta"],
        )

    raise ValueError(
        f"Unknown distribution: {distribution}"
    )


def generate_customer_behavior(
    customers: pd.DataFrame,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Generate individual customer behavioral profiles."""

    rng = np.random.default_rng(seed)

    variables = list(CUSTOMER_BEHAVIOR_CONFIG)
    matrix = build_correlation_matrix()

    gaussian_samples = rng.multivariate_normal(
        mean=np.zeros(len(variables)),
        cov=matrix,
        size=len(customers),
    )

    probabilities = norm.cdf(gaussian_samples)

    records = {
        "customer_id": customers["customer_id"].to_numpy()
    }

    for i, variable in enumerate(variables):

        records[variable] = transform_distribution(
            probabilities[:, i],
            CUSTOMER_BEHAVIOR_CONFIG[variable],
        )

    categories = list(PRODUCT_CATEGORIES)

    preferences = rng.dirichlet(
        np.full(
            len(categories),
            CATEGORY_PREFERENCE_CONCENTRATION,
        ),
        size=len(customers),
    )

    for i, category in enumerate(categories):
        records[f"preference_{category}"] = preferences[:, i]

    return pd.DataFrame(records)

def validate_customer_behavior(
    behavior: pd.DataFrame,
    customers: pd.DataFrame,
) -> None:
    """Validate latent customer behavioral profiles."""

    preference_columns = [
        f"preference_{category}"
        for category in PRODUCT_CATEGORIES
    ]

    expected_columns = [
        "customer_id",
        *CUSTOMER_BEHAVIOR_CONFIG,
        *preference_columns,
    ]

    if list(behavior.columns) != expected_columns:
        raise ValueError("Invalid behavioral columns.")

    if len(behavior) != len(customers):
        raise ValueError("Invalid behavioral record count.")

    if behavior.isna().any().any():
        raise ValueError("Missing behavioral values.")

    if not pd.api.types.is_integer_dtype(
        behavior["customer_id"]
    ):
        raise ValueError("Invalid customer ID type.")

    if not behavior["customer_id"].is_unique:
        raise ValueError("Duplicate customer IDs.")

    if set(behavior["customer_id"]) != set(
        customers["customer_id"]
    ):
        raise ValueError("Customer ID mismatch.")

    for column in expected_columns[1:]:

        values = behavior[column]

        if (
            not pd.api.types.is_numeric_dtype(values)
            or pd.api.types.is_bool_dtype(values)
            or pd.api.types.is_complex_dtype(values)
        ):
            raise ValueError(f"Invalid numeric type: {column}")

        if not np.isfinite(values.to_numpy()).all():
            raise ValueError(f"Non-finite values: {column}")

    for variable, config in CUSTOMER_BEHAVIOR_CONFIG.items():

        values = behavior[variable]

        if config["distribution"] == "lognormal":
            minimum = config["min"]
            maximum = config["max"]

        elif config["distribution"] == "beta":
            minimum = 0
            maximum = 1

        else:
            raise ValueError("Unknown distribution.")

        if not values.between(minimum, maximum).all():
            raise ValueError(f"Invalid range: {variable}")

    preferences = behavior[preference_columns]

    if not (
        (preferences >= 0) & (preferences <= 1)
    ).all().all():
        raise ValueError("Invalid category preferences.")

    if not np.allclose(
        preferences.sum(axis=1),
        1.0,
        atol=1e-8,
        rtol=0,
    ):
        raise ValueError("Category preferences must sum to 1.")

def validate_behavior_correlations(
    behavior: pd.DataFrame,
    tolerance: float = 0.15,
) -> None:
    """Check approximate behavioral correlations."""

    for (first, second), target in (
        CUSTOMER_BEHAVIOR_CORRELATIONS.items()
    ):
        observed = behavior[first].corr(
            behavior[second],
            method="spearman",
        )

        expected = (
            6 / np.pi
        ) * np.arcsin(target / 2)

        if not np.isfinite(observed):
            raise ValueError("Undefined correlation.")

        if abs(observed - expected) > tolerance:
            raise ValueError(
                f"Correlation deviation: {first} / {second}. "
                f"Expected: {expected:.3f}, "
                f"Observed: {observed:.3f}"
            )

def export_customer_behavior(
    behavior: pd.DataFrame,
    customers: pd.DataFrame,
    output_dir: Path = RAW_DATA_DIR,
) -> Path:
    """Validate and export latent customer behavior."""

    validate_customer_behavior(behavior, customers)

    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "customer_behavior.csv"

    behavior.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
        float_format="%.12f",
    )

    return output_path

def main() -> None:
    """Generate and inspect customer behavior."""

    customers = generate_customers()
    behavior = generate_customer_behavior(customers)
    validate_customer_behavior(behavior, customers)
    validate_behavior_correlations(behavior)

    print("Behavioral validation passed.")

    print(behavior.head().to_string(index=False))
    print(f"\nDataset shape: {behavior.shape}")

    print("\nBehavioral statistics:")
    print(
        behavior[list(CUSTOMER_BEHAVIOR_CONFIG)]
        .describe()
        .round(3)
    )

    print("\nObserved correlations:")

    for first, second in CUSTOMER_BEHAVIOR_CORRELATIONS:
        correlation = behavior[first].corr(behavior[second])

        print(f"{first} / {second}: {correlation:.3f}")
    output_path = export_customer_behavior(
        behavior, customers
    )

    print(f"\nOutput file: {output_path}")

if __name__ == "__main__":
    main()
