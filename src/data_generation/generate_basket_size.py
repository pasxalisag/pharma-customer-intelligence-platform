
"""Generate customer-specific order basket sizes."""

import numpy as np

from config.settings import (
    CHANNEL_CONFIG,
    N_PRODUCTS,
    BASKET_SIZE_DISTRIBUTION,
    BASKET_SIZE_DISPERSION,
)


def calculate_expected_basket_size(
    channel: str,
    basket_size_factor: float,
) -> float:
    """Calculate expected distinct SKUs per order."""

    if not np.isfinite(basket_size_factor) or basket_size_factor <= 0:
        raise ValueError("Invalid basket size factor.")

    config = CHANNEL_CONFIG[channel]

    mean = (
        config["avg_skus_per_order"]
        * basket_size_factor
    )

    return float(np.clip(
        mean,
        config["min_skus_per_order"],
        min(config["max_skus_per_order"], N_PRODUCTS),
    ))


def generate_basket_size(
    channel: str,
    basket_size_factor: float,
    rng: np.random.Generator,
) -> int:
    """Sample the number of distinct SKUs per order."""

    if BASKET_SIZE_DISTRIBUTION != "negative_binomial":
        raise ValueError("Unsupported basket size distribution.")

    config = CHANNEL_CONFIG[channel]

    minimum = config["min_skus_per_order"]
    maximum = min(
        config["max_skus_per_order"],
        N_PRODUCTS,
    )

    if not 1 <= minimum <= maximum:
        raise ValueError("Invalid basket size limits.")

    mean = calculate_expected_basket_size(
        channel,
        basket_size_factor,
    )

    dispersion = BASKET_SIZE_DISPERSION[channel]

    if not np.isfinite(dispersion) or dispersion <= 0:
        raise ValueError("Invalid basket size dispersion.")

    probability = dispersion / (dispersion + mean)

    count = rng.negative_binomial(
        dispersion,
        probability,
    )

    return int(np.clip(
        count,
        minimum,
        maximum,
    ))