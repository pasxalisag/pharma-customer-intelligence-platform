
"""Generate synthetic order items."""

import numpy as np
import pandas as pd
from pathlib import Path

from config.settings import (
    RANDOM_SEED,
    RAW_DATA_DIR,    
    CHANNEL_CONFIG,
    MIN_QUANTITY_PER_SKU,
    PRICE_DECIMAL_PLACES,
    COST_DECIMAL_PLACES,
    DISCOUNT_DECIMAL_PLACES,
)

from src.data_generation.generate_channels import CHANNEL_IDS
from src.data_generation.generate_basket_size import generate_basket_size
from src.data_generation.generate_product_popularity import generate_product_popularity
from src.data_generation.generate_product_preferences import calculate_product_probabilities
from src.data_generation.select_order_products import select_order_products
from src.data_generation.generate_quantity import generate_quantity
from src.data_generation.generate_historical_prices import generate_historical_prices
from src.data_generation.generate_discount import generate_discount


ORDER_ITEM_COLUMNS = [
    "order_item_id",
    "order_id",
    "product_id",
    "quantity",
    "unit_list_price",
    "discount_rate",
    "unit_cost",
]


def generate_order_items(
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    products: pd.DataFrame,
    customer_behavior: pd.DataFrame,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Generate product-level order transactions."""

    seeds = np.random.SeedSequence(seed).spawn(6)

    annual_rngs = {
        year: [
            np.random.default_rng(s)
            for s in np.random.SeedSequence(
                [seed, year, 100]
            ).spawn(4)
        ]
        for year in sorted(
            pd.to_datetime(orders["order_date"]).dt.year.unique()
        )
    }

    popularity_seed = int(seeds[4].generate_state(1)[0])
    pricing_seed = int(seeds[5].generate_state(1)[0])

    products = products.sort_values(
        "product_id"
    ).reset_index(drop=True)

    product_ids = products["product_id"].to_numpy()

    popularity = generate_product_popularity(
        products,
        seed=popularity_seed,
    )

    historical_prices = generate_historical_prices(
        products,
        seed=pricing_seed,
    )

    price_lookup = {
        (row.product_id, row.year): (
            row.unit_list_price,
            row.unit_cost,
        )
        for row in historical_prices.itertuples(index=False)
    }

    channel_names = {
        value: key
        for key, value in CHANNEL_IDS.items()
    }

    customer_index = customers.set_index("customer_id")

    if not customer_index.index.is_unique:
        raise ValueError("Duplicate customer IDs.")

    customer_channels = customer_index["channel_id"].to_dict()

    behavior_lookup = customer_behavior.set_index("customer_id")

    if not behavior_lookup.index.is_unique:
        raise ValueError("Duplicate behavioral customer IDs.")

    probability_cache = {}

    previous_products = {}

    orders = orders.copy()

    orders["order_date"] = pd.to_datetime(
        orders["order_date"]
    )

    orders = orders.sort_values(
        ["order_date", "order_id"]
    )

    records = []

    for order in orders.itertuples(index=False):

        customer_id = order.customer_id

        channel = channel_names[
            customer_channels[customer_id]
        ]

        behavior = behavior_lookup.loc[customer_id]

        year = order.order_date.year

        (
            basket_rng,
            selection_rng,
            quantity_rng,
            discount_rng,
        ) = annual_rngs[year]

        if customer_id not in probability_cache:

            probability_cache[customer_id] = (
                calculate_product_probabilities(
                    products,
                    popularity,
                    behavior,
                )
            )

        basket_size = generate_basket_size(
            channel,
            behavior["basket_size_factor"],
            basket_rng,
        )

        selected_products = select_order_products(
            product_ids,
            probability_cache[customer_id],
            basket_size,
            behavior["loyalty_score"],
            previous_products.get(
                customer_id,
                np.array([], dtype=int),
            ),
            selection_rng,
        )

        for product_id in selected_products:

            quantity = generate_quantity(
                channel,
                behavior["quantity_factor"],
                quantity_rng,
            )

            discount = generate_discount(
                channel,
                behavior["discount_sensitivity"],
                discount_rng,
            )

            unit_list_price, unit_cost = price_lookup[
                (product_id, year)
            ]

            records.append((
                order.order_id,
                int(product_id),
                quantity,
                unit_list_price,
                discount,
                unit_cost,
            ))

        if order.order_status == "Completed":

            previous_products[customer_id] = (
                selected_products.copy()
            )

    items = pd.DataFrame(
        records,
        columns=ORDER_ITEM_COLUMNS[1:],
    )

    items = items.sort_values(
        ["order_id", "product_id"]
    ).reset_index(drop=True)

    items.insert(
        0,
        "order_item_id",
        range(1, len(items) + 1),
    )

    return items[ORDER_ITEM_COLUMNS]

def validate_order_items(
    items: pd.DataFrame,
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    products: pd.DataFrame,
    seed: int = RANDOM_SEED,
) -> None:
    """Validate order item integrity and business rules."""

    if list(items.columns) != ORDER_ITEM_COLUMNS:
        raise ValueError("Invalid order item schema.")

    if items.empty:
        raise ValueError("Empty order items dataset.")

    if items.isna().any().any():
        raise ValueError("Missing order item values.")

    if not items["order_item_id"].eq(
        np.arange(1, len(items) + 1)
    ).all():
        raise ValueError("Invalid order item IDs.")

    if set(items["order_id"]) != set(orders["order_id"]):
        raise ValueError("Invalid order coverage.")

    if not items["product_id"].isin(
        products["product_id"]
    ).all():
        raise ValueError("Invalid product references.")

    if items.duplicated(
        ["order_id", "product_id"]
    ).any():
        raise ValueError("Duplicate order-product pairs.")

    numeric_columns = [
        "quantity",
        "unit_list_price",
        "discount_rate",
        "unit_cost",
    ]

    if not np.isfinite(
        items[numeric_columns].to_numpy(dtype=float)
    ).all():
        raise ValueError("Invalid numeric values.")

    if (
        (items["quantity"] < MIN_QUANTITY_PER_SKU).any()
        or (items["quantity"] % 1 != 0).any()
    ):
        raise ValueError("Invalid quantities.")

    if (items["unit_list_price"] <= 0).any():
        raise ValueError("Invalid list prices.")

    if (items["unit_cost"] < 0).any():
        raise ValueError("Invalid unit costs.")

    if not items["discount_rate"].between(0, 1).all():
        raise ValueError("Invalid discount rates.")

    decimal_rules = {
        "unit_list_price": PRICE_DECIMAL_PLACES,
        "unit_cost": COST_DECIMAL_PLACES,
        "discount_rate": DISCOUNT_DECIMAL_PLACES,
    }

    for column, decimals in decimal_rules.items():

        values = items[column].to_numpy(dtype=float)

        if not np.allclose(
            values,
            np.round(values, decimals),
            rtol=0,
            atol=1e-9,
        ):
            raise ValueError(f"Invalid precision: {column}")

    order_context = orders[
        ["order_id", "customer_id", "order_date"]
    ].merge(
        customers[["customer_id", "channel_id"]],
        on="customer_id",
        validate="many_to_one",
    )

    if len(order_context) != len(orders):
        raise ValueError("Missing customer references.")

    order_context["year"] = pd.to_datetime(
        order_context["order_date"]
    ).dt.year

    data = items.merge(
        order_context[
            ["order_id", "channel_id", "year"]
        ],
        on="order_id",
        validate="many_to_one",
    )

    if len(data) != len(items):
        raise ValueError("Missing order references.")

    if not data["channel_id"].isin(
        CHANNEL_IDS.values()
    ).all():
        raise ValueError("Invalid channel references.")

    for channel, channel_id in CHANNEL_IDS.items():

        subset = data[
            data["channel_id"].eq(channel_id)
        ]

        config = CHANNEL_CONFIG[channel]

        basket_sizes = subset.groupby(
            "order_id"
        ).size()

        if not basket_sizes.between(
            config["min_skus_per_order"],
            min(config["max_skus_per_order"], len(products)),
        ).all():
            raise ValueError(f"Invalid basket size: {channel}")

        if not subset["discount_rate"].between(
            config["min_discount"],
            config["max_discount"],
        ).all():
            raise ValueError(f"Invalid discounts: {channel}")

    pricing_seed = int(
        np.random.SeedSequence(seed)
        .spawn(6)[5]
        .generate_state(1)[0]
    )

    historical_prices = generate_historical_prices(
        products,
        seed=pricing_seed,
    )

    data = data.merge(
        historical_prices,
        on=["product_id", "year"],
        suffixes=("", "_expected"),
        validate="many_to_one",
        how="left",
    )

    for column in ["unit_list_price", "unit_cost"]:

        if not np.allclose(
            data[column],
            data[f"{column}_expected"],
            rtol=0,
            atol=1e-9,
        ):
            raise ValueError(f"Invalid historical {column}.")

def export_order_items(
    items: pd.DataFrame,
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    products: pd.DataFrame,
    output_dir: Path = RAW_DATA_DIR,
    seed: int = RANDOM_SEED,
) -> Path:
    """Validate and export order items."""

    validate_order_items(
        items,
        orders,
        customers,
        products,
        seed=seed,
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "order_items.csv"

    items.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
    )

    return output_path

def main() -> None:
    """Generate and inspect order items."""

    orders = pd.read_csv(
        RAW_DATA_DIR / "orders.csv"
    )

    customers = pd.read_csv(
        RAW_DATA_DIR / "customers.csv"
    )

    products = pd.read_csv(
        RAW_DATA_DIR / "products.csv"
    )

    behavior = pd.read_csv(
        RAW_DATA_DIR / "customer_behavior.csv"
    )

    items = generate_order_items(
        orders,
        customers,
        products,
        behavior,
    )

    print("Dataset shape:", items.shape)

    print("\nSample:")
    print(items.head())

    print("\nTotal units:", items["quantity"].sum())

    print("\nAverage basket size:")
    print(items.groupby("order_id").size().mean())

    print("\nDuplicate order-product pairs:")
    print(items.duplicated(
        ["order_id", "product_id"]
    ).sum())

    print("\nOrders covered:")
    print(items["order_id"].nunique())

    output_path = export_order_items(
        items,
        orders,
        customers,
        products,
    )

    print("\nValidation: PASSED")
    print("Exported:", output_path)

if __name__ == "__main__":
    main()