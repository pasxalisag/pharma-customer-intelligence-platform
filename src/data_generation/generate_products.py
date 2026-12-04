
"""Generate synthetic product master data."""

from datetime import date, timedelta
from pathlib import Path
from math import isfinite
from random import Random

import pandas as pd

from config.product_catalog import PRODUCT_CATALOG
from config.settings import (
    RANDOM_SEED,
    RAW_DATA_DIR,
    START_DATE,
    N_STANDARD_PRODUCTS,
    N_PREMIUM_PRODUCTS,
    N_PRODUCTS,
    ANNUAL_COST_CALIBRATION_FACTORS,
    PRODUCT_CATEGORIES,
    PRODUCT_PRICE_CONFIG,
    PRODUCT_COST_CONFIG,
    PRODUCT_LAUNCH_DATE_MIN,
    PRODUCT_LAUNCH_DATE_MAX,
    PRODUCT_IS_ACTIVE,
    PRODUCT_PRICE_BETA_ALPHA,
    PRODUCT_PRICE_BETA_BETA,
    PRODUCT_COST_BETA_CONCENTRATION,
    PRODUCT_SKU_PREFIX,
    PRODUCT_SKU_DIGITS,
)


def generate_product_names(
    category: str,
    count: int,
    rng: Random,
) -> list[str]:
    """Generate unique product names using packaging variants."""

    if category == "Sports Nutrition":
        packages = [
            "250 g Powder",
            "500 g Powder",
            "1000 g Powder",
        ]
    elif category == "Omega-3 & Fatty Acids":
        packages = [
            "30 Softgels",
            "60 Softgels",
            "90 Softgels",
        ]
    else:
        packages = [
            "30 Capsules",
            "60 Capsules",
            "90 Capsules",
            "120 Capsules",
        ]

    candidates = [
        f"{name} {package}"
        for name in PRODUCT_CATALOG[category]
        for package in packages
    ]

    return rng.sample(candidates, count)


def generate_list_price(
    category: str,
    price_tier: str,
    rng: Random,
) -> float:
    """Generate a base-year wholesale price."""

    config = PRODUCT_PRICE_CONFIG[category]

    if price_tier == "Premium":
        minimum, maximum = config["premium_range"]
        price = rng.uniform(minimum, maximum)
    else:
        minimum, maximum = config["standard_range"]

        factor = rng.betavariate(
            PRODUCT_PRICE_BETA_ALPHA,
            PRODUCT_PRICE_BETA_BETA,
        )

        price = minimum + factor * (maximum - minimum)

    return round(price, 2)


def generate_unit_cost(
    list_price: float,
    price_tier: str,
    rng: Random,
) -> float:
    """Generate a base-year unit cost."""

    config = PRODUCT_COST_CONFIG[price_tier]

    minimum = config["min_cost_ratio"]
    maximum = config["max_cost_ratio"]
    mean = config["mean_cost_ratio"]

    scaled_mean = (mean - minimum) / (maximum - minimum)

    alpha = scaled_mean * PRODUCT_COST_BETA_CONCENTRATION
    beta = (1 - scaled_mean) * PRODUCT_COST_BETA_CONCENTRATION

    ratio = minimum + (
        maximum - minimum
    ) * rng.betavariate(alpha, beta)

    return round(list_price * ratio, 2)


def generate_launch_date(rng: Random) -> date:
    """Generate a product launch date."""

    days = (
        PRODUCT_LAUNCH_DATE_MAX - PRODUCT_LAUNCH_DATE_MIN
    ).days

    return PRODUCT_LAUNCH_DATE_MIN + timedelta(
        days=rng.randint(0, days)
    )


def generate_products(
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Generate the synthetic product master table."""

    rng = Random(seed)

    records = []
    product_id = 1

    for category, count in PRODUCT_CATEGORIES.items():

        names = generate_product_names(
            category, count, rng
        )

        premium_count = PRODUCT_PRICE_CONFIG[
            category
        ]["premium_count"]

        price_tiers = (
            ["Standard"] * (count - premium_count)
            + ["Premium"] * premium_count
        )

        rng.shuffle(price_tiers)

        for name, price_tier in zip(
            names, price_tiers, strict=True
        ):
            list_price = generate_list_price(
                category, price_tier, rng
            )

            unit_cost = generate_unit_cost(
                list_price, price_tier, rng
            )

            unit_cost = round(
                unit_cost * ANNUAL_COST_CALIBRATION_FACTORS[START_DATE.year],
                2,
            )

            records.append({
                "product_id": product_id,
                "sku": (
                    f"{PRODUCT_SKU_PREFIX}"
                    f"{product_id:0{PRODUCT_SKU_DIGITS}d}"
                ),
                "product_name": name,
                "category": category,
                "price_tier": price_tier,
                "list_price": list_price,
                "unit_cost": unit_cost,
                "launch_date": generate_launch_date(rng),
                "is_active": PRODUCT_IS_ACTIVE,
            })

            product_id += 1

    return pd.DataFrame(records)

def validate_products(df: pd.DataFrame) -> None:
    """Validate product master data."""

    expected_columns = [
        "product_id",
        "sku",
        "product_name",
        "category",
        "price_tier",
        "list_price",
        "unit_cost",
        "launch_date",
        "is_active",
    ]

    if list(df.columns) != expected_columns:
        raise ValueError("Invalid product table columns.")

    if len(df) != N_PRODUCTS:
        raise ValueError("Invalid product count.")

    if df.isna().any().any():
        raise ValueError("Missing product values.")

    if not pd.api.types.is_integer_dtype(df["product_id"]):
        raise ValueError("Product IDs must be integers.")

    if not df["product_id"].is_unique:
        raise ValueError("Duplicate product IDs.")

    if set(df["product_id"]) != set(range(1, N_PRODUCTS + 1)):
        raise ValueError("Invalid product IDs.")

    for column in ("sku", "product_name"):
        if not df[column].is_unique:
            raise ValueError(f"Duplicate values in {column}.")

    text_limits = {
        "sku": 20,
        "product_name": 150,
        "category": 80,
        "price_tier": 20,
    }

    for column, limit in text_limits.items():
        if not df[column].map(
            lambda x: isinstance(x, str)
            and bool(x.strip())
            and len(x) <= limit
        ).all():
            raise ValueError(f"Invalid text in {column}.")

    expected_skus = df["product_id"].map(
        lambda x: f"{PRODUCT_SKU_PREFIX}{x:0{PRODUCT_SKU_DIGITS}d}"
    )

    if not df["sku"].eq(expected_skus).all():
        raise ValueError("Product ID and SKU mismatch.")

    if df["category"].value_counts().to_dict() != PRODUCT_CATEGORIES:
        raise ValueError("Invalid category distribution.")

    expected_tiers = {
        "Standard": N_STANDARD_PRODUCTS,
        "Premium": N_PREMIUM_PRODUCTS,
    }

    if df["price_tier"].value_counts().to_dict() != expected_tiers:
        raise ValueError("Invalid price tier distribution.")

    for category, config in PRODUCT_PRICE_CONFIG.items():
        premium_count = (
            (df["category"] == category)
            & (df["price_tier"] == "Premium")
        ).sum()

        if premium_count != config["premium_count"]:
            raise ValueError(f"Invalid premium count in {category}.")

    for column in ("list_price", "unit_cost"):
        if (
            not pd.api.types.is_numeric_dtype(df[column])
            or pd.api.types.is_bool_dtype(df[column])
            or pd.api.types.is_complex_dtype(df[column])
        ):
            raise ValueError(f"{column} must be numeric.")

        if not df[column].map(isfinite).all():
            raise ValueError(f"Non-finite values in {column}.")

        if not df[column].eq(df[column].round(2)).all():
            raise ValueError(f"Invalid decimal precision in {column}.")

    if not df["list_price"].gt(0).all():
        raise ValueError("List prices must be positive.")

    if not df["unit_cost"].ge(0).all():
        raise ValueError("Unit costs cannot be negative.")

    for row in df.itertuples(index=False):
        config = PRODUCT_PRICE_CONFIG[row.category]

        range_key = (
            "premium_range"
            if row.price_tier == "Premium"
            else "standard_range"
        )

        minimum, maximum = config[range_key]

        if not minimum <= row.list_price <= maximum:
            raise ValueError(f"Invalid price for {row.sku}.")

        cost_config = PRODUCT_COST_CONFIG[row.price_tier]

        min_cost = row.list_price * cost_config["min_cost_ratio"]
        max_cost = row.list_price * cost_config["max_cost_ratio"]

        if not min_cost - 0.005001 <= row.unit_cost <= max_cost + 0.005001:
            raise ValueError(f"Invalid unit cost for {row.sku}.")

    if not df["launch_date"].map(
        lambda x: type(x) is date
    ).all():
        raise ValueError("Invalid launch date type.")

    if not df["launch_date"].between(
        PRODUCT_LAUNCH_DATE_MIN,
        PRODUCT_LAUNCH_DATE_MAX,
    ).all():
        raise ValueError("Invalid launch date range.")

    if not df["launch_date"].lt(START_DATE).all():
        raise ValueError("Products must exist before simulation starts.")

    if not pd.api.types.is_bool_dtype(df["is_active"]):
        raise ValueError("Active status must be boolean.")

    if not df["is_active"].eq(PRODUCT_IS_ACTIVE).all():
        raise ValueError("Invalid product active status.")

def export_products(
    df: pd.DataFrame,
    output_dir: Path = RAW_DATA_DIR,
) -> Path:
    """Validate and export product master data."""

    validate_products(df)

    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "products.csv"

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
        float_format="%.2f",
    )

    return output_path

def main() -> None:
    """Run product generation and export."""

    df = generate_products()
    output_path = export_products(df)

    print("Products generated and validated successfully.")
    print(f"Total products: {len(df)}")
    print(df["price_tier"].value_counts())
    print(df["list_price"].describe())
    print(f"Output file: {output_path}")


if __name__ == "__main__":
    main()