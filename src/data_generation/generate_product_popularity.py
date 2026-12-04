
"""Assign latent popularity profiles to products."""

import numpy as np
import pandas as pd

from config.settings import (
    RANDOM_SEED,
    N_PRODUCTS,
    PRODUCT_POPULARITY_CONFIG,
    PRODUCT_POPULARITY_WEIGHTS,
)


def generate_product_popularity(
    products: pd.DataFrame,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Assign reproducible product popularity groups."""

    if len(products) != N_PRODUCTS:
        raise ValueError("Invalid product count.")

    if products["product_id"].duplicated().any():
        raise ValueError("Duplicate product IDs.")

    rng = np.random.default_rng(seed)

    products = products.sort_values(
        "product_id"
    ).reset_index(drop=True)

    groups = []

    for group, config in PRODUCT_POPULARITY_CONFIG.items():

        count = round(
            N_PRODUCTS * config["product_share"]
        )

        groups.extend([group] * count)

    if len(groups) != N_PRODUCTS:
        raise ValueError("Invalid popularity allocation.")

    rng.shuffle(groups)

    profiles = pd.DataFrame({
        "product_id": products["product_id"],
        "popularity_group": groups,
    })

    profiles["popularity_weight"] = (
        profiles["popularity_group"]
        .map(PRODUCT_POPULARITY_WEIGHTS)
    )

    return profiles