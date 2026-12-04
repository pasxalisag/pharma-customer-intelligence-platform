
"""Generate customer-specific order item quantities."""

import numpy as np

from config.settings import (
    CHANNEL_CONFIG,
    QUANTITY_DISTRIBUTION,
    QUANTITY_DISPERSION,
    MIN_QUANTITY_PER_SKU,
)


def calculate_expected_quantity(
    channel: str,
    quantity_factor: float,
) -> float:
    """Calculate expected units per order item."""

    if not np.isfinite(quantity_factor) or quantity_factor <= 0:
        raise ValueError("Invalid quantity factor.")

    mean = (
        CHANNEL_CONFIG[channel]["avg_quantity_per_sku"]
        * quantity_factor
    )

    return max(
        float(MIN_QUANTITY_PER_SKU),
        mean,
    )


def generate_quantity(
    channel: str,
    quantity_factor: float,
    rng: np.random.Generator,
) -> int:
    """Sample a positive quantity using Negative Binomial."""

    if QUANTITY_DISTRIBUTION != "negative_binomial":
        raise ValueError("Unsupported quantity distribution.")

    mean = calculate_expected_quantity(
        channel,
        quantity_factor,
    )

    dispersion = QUANTITY_DISPERSION[channel]

    if not np.isfinite(dispersion) or dispersion <= 0:
        raise ValueError("Invalid quantity dispersion.")

    adjusted_mean = mean - MIN_QUANTITY_PER_SKU

    probability = dispersion / (
        dispersion + adjusted_mean
    )

    quantity = rng.negative_binomial(
        dispersion,
        probability,
    )

    return int(quantity) + MIN_QUANTITY_PER_SKU