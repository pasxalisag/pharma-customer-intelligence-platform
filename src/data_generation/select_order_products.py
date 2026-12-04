
"""Select unique products for customer orders."""

import numpy as np

from config.settings import (
    PRODUCT_SELECTION_WITH_REPLACEMENT,
    PRODUCT_LOYALTY_STRENGTH,
)


def select_order_products(
    product_ids: np.ndarray,
    probabilities: np.ndarray,
    basket_size: int,
    loyalty_score: float,
    previous_product_ids: np.ndarray,
    rng: np.random.Generator,
) -> np.ndarray:
    """Select products using preferences and purchase history."""

    product_ids = np.asarray(product_ids)

    weights = np.array(
        probabilities,
        dtype=float,
        copy=True,
    )

    if product_ids.ndim != 1 or weights.ndim != 1:
        raise ValueError("Invalid input dimensions.")

    if len(product_ids) != len(weights):
        raise ValueError("Inconsistent product probabilities.")

    if len(np.unique(product_ids)) != len(product_ids):
        raise ValueError("Duplicate product IDs.")

    if not 1 <= basket_size <= len(product_ids):
        raise ValueError("Invalid basket size.")

    if not 0 <= loyalty_score <= 1:
        raise ValueError("Invalid loyalty score.")

    if not np.isfinite(weights).all() or (weights <= 0).any():
        raise ValueError("Invalid product probabilities.")

    previous_mask = np.isin(
        product_ids,
        previous_product_ids,
    )

    weights[previous_mask] *= (
        1 + PRODUCT_LOYALTY_STRENGTH * loyalty_score
    )

    weights /= weights.sum()

    return rng.choice(
        product_ids,
        size=basket_size,
        replace=PRODUCT_SELECTION_WITH_REPLACEMENT,
        p=weights,
    )