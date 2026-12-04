
"""Generate customer-specific order item discounts."""

import numpy as np

from config.settings import (
    CHANNEL_CONFIG,
    DISCOUNT_BETA_CONCENTRATION,
    DISCOUNT_SENSITIVITY_CENTER,
    DISCOUNT_SENSITIVITY_STRENGTH,
    DISCOUNT_DECIMAL_PLACES,
)


def calculate_expected_discount(
    channel: str,
    discount_sensitivity: float,
) -> float:
    """Calculate customer-specific expected discount."""

    if not 0 <= discount_sensitivity <= 1:
        raise ValueError("Invalid discount sensitivity.")

    config = CHANNEL_CONFIG[channel]

    minimum = config["min_discount"]
    maximum = config["max_discount"]
    average = config["avg_discount"]

    adjustment = (
        (discount_sensitivity - DISCOUNT_SENSITIVITY_CENTER[channel])
        * (maximum - minimum)
        * DISCOUNT_SENSITIVITY_STRENGTH
    )

    return float(np.clip(
        average + adjustment,
        minimum,
        maximum,
    ))


def generate_discount(
    channel: str,
    discount_sensitivity: float,
    rng: np.random.Generator,
) -> float:
    """Sample a bounded discount using Beta distribution."""

    config = CHANNEL_CONFIG[channel]

    minimum = config["min_discount"]
    maximum = config["max_discount"]

    if not 0 <= minimum < maximum <= 1:
        raise ValueError("Invalid discount limits.")

    mean = calculate_expected_discount(
        channel,
        discount_sensitivity,
    )

    scaled_mean = (mean - minimum) / (
        maximum - minimum
    )

    scaled_mean = np.clip(
        scaled_mean,
        0.001,
        0.999,
    )

    concentration = DISCOUNT_BETA_CONCENTRATION

    if not np.isfinite(concentration) or concentration <= 0:
        raise ValueError("Invalid beta concentration.")

    alpha = scaled_mean * concentration
    beta = (1 - scaled_mean) * concentration

    discount = minimum + (
        maximum - minimum
    ) * rng.beta(alpha, beta)

    return round(
        float(discount),
        DISCOUNT_DECIMAL_PLACES,
    )