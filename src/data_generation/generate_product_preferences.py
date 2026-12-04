
"""Calculate customer-specific product selection probabilities."""

import numpy as np
import pandas as pd

from config.settings import (
    PRODUCT_PREFERENCE_ENABLED,
    PRODUCT_CATEGORY_PREFERENCE_FLOOR,
    PRODUCT_CATEGORY_PREFERENCE_POWER,
    PRODUCT_PREMIUM_AFFINITY_STRENGTH,
    PRODUCT_PRICE_SENSITIVITY_STRENGTH,
)


def calculate_product_probabilities(
    products: pd.DataFrame,
    popularity: pd.DataFrame,
    behavior: pd.Series,
) -> np.ndarray:
    """Calculate selection probabilities in product row order."""

    weights = products["product_id"].map(
        popularity.set_index("product_id")["popularity_weight"]
    ).to_numpy(dtype=float, copy=True)

    if PRODUCT_PREFERENCE_ENABLED:

        category_preferences = np.array([
            behavior[f"preference_{category}"]
            for category in products["category"]
        ], dtype=float)

        if (
            not np.isfinite(category_preferences).all()
            or (category_preferences < 0).any()
        ):
            raise ValueError("Invalid category preferences.")

        category_weights = (
            category_preferences
            + PRODUCT_CATEGORY_PREFERENCE_FLOOR
        ) ** PRODUCT_CATEGORY_PREFERENCE_POWER

        premium_affinity = float(
            behavior["premium_affinity"]
        )

        price_sensitivity = float(
            behavior["price_sensitivity"]
        )

        if not 0 <= premium_affinity <= 1:
            raise ValueError("Invalid premium affinity.")

        if not np.isfinite(price_sensitivity) or price_sensitivity < 0:
            raise ValueError("Invalid price sensitivity.")

        premium_mask = products["price_tier"].eq(
            "Premium"
        ).to_numpy()

        premium_weights = np.where(
            premium_mask,
            np.exp(
                PRODUCT_PREMIUM_AFFINITY_STRENGTH
                * (2 * premium_affinity - 1)
            ),
            1.0,
        )

        prices = products["list_price"].to_numpy(
            dtype=float
        )

        if not np.isfinite(prices).all() or (prices <= 0).any():
            raise ValueError("Invalid product prices.")

        relative_prices = prices / np.median(prices)

        price_weights = np.exp(
            -PRODUCT_PRICE_SENSITIVITY_STRENGTH
            * price_sensitivity
            * (relative_prices - 1)
        )

        weights *= (
            category_weights
            * premium_weights
            * price_weights
        )

    if not np.isfinite(weights).all() or (weights <= 0).any():
        raise ValueError("Invalid product weights.")

    return weights / weights.sum()