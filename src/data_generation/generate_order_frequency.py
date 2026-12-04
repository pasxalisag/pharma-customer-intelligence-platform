
"""Generate annual customer order frequencies."""

from datetime import date

import numpy as np

from config.settings import (
    CHANNEL_CONFIG,
    ORDER_FREQUENCY_DISTRIBUTION,
    ORDER_FREQUENCY_DISPERSION,
    ORDER_EXPOSURE_ADJUSTMENT,
    ORDER_MIN_COUNT,
)


def calculate_customer_exposure(
    acquisition_date: date,
    churn_date: date | None,
    year: int,
) -> float:
    """Calculate the active fraction of a calendar year."""

    year_start = date(year, 1, 1)
    year_end = date(year + 1, 1, 1)

    active_start = max(year_start, acquisition_date)

    active_end = min(
        year_end,
        churn_date if churn_date is not None else year_end,
    )

    active_days = max(
        0,
        (active_end - active_start).days,
    )

    total_days = (year_end - year_start).days

    return active_days / total_days


def calculate_expected_orders(
    channel: str,
    frequency_factor: float,
    exposure: float,
) -> float:
    """Calculate expected annual customer orders."""

    if not np.isfinite(frequency_factor) or frequency_factor <= 0:
        raise ValueError("Invalid frequency factor.")

    if not 0 <= exposure <= 1:
        raise ValueError("Invalid customer exposure.")

    if exposure == 0:
        return 0.0

    base_frequency = CHANNEL_CONFIG[channel][
        "annual_order_frequency"
    ]

    expected_orders = base_frequency * frequency_factor

    if ORDER_EXPOSURE_ADJUSTMENT:
        expected_orders *= exposure

    return float(expected_orders)


def generate_order_count(
    channel: str,
    frequency_factor: float,
    exposure: float,
    rng: np.random.Generator,
) -> int:
    """Sample annual orders using Negative Binomial."""

    if ORDER_FREQUENCY_DISTRIBUTION != "negative_binomial":
        raise ValueError("Unsupported order distribution.")

    mean = calculate_expected_orders(
        channel,
        frequency_factor,
        exposure,
    )

    if mean == 0:
        return 0

    dispersion = ORDER_FREQUENCY_DISPERSION[channel]

    if not np.isfinite(dispersion) or dispersion <= 0:
        raise ValueError("Invalid dispersion.")

    probability = dispersion / (dispersion + mean)

    count = rng.negative_binomial(
        dispersion,
        probability,
    )

    return max(ORDER_MIN_COUNT, int(count))