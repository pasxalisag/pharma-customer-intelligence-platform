
"""Generate customer order dates with seasonal patterns."""

from datetime import date, timedelta

import numpy as np

from config.settings import (
    NORMALIZED_MONTHLY_SEASONALITY,
    ORDER_SEASONALITY_ENABLED,
    ORDER_ALLOW_SAME_DAY,
)


def generate_active_dates(
    acquisition_date: date,
    churn_date: date | None,
    year: int,
) -> list[date]:
    """Return all eligible order dates."""

    start = max(
        date(year, 1, 1),
        acquisition_date,
    )

    end = min(
        date(year + 1, 1, 1),
        churn_date if churn_date is not None
        else date(year + 1, 1, 1),
    )

    return [
        start + timedelta(days=i)
        for i in range(max(0, (end - start).days))
    ]


def calculate_date_probabilities(
    active_dates: list[date],
    seasonality_sensitivity: float,
) -> np.ndarray:
    """Calculate customer-specific seasonal probabilities."""

    if not 0 <= seasonality_sensitivity <= 1:
        raise ValueError("Invalid seasonality sensitivity.")

    if not active_dates:
        return np.array([], dtype=float)

    if ORDER_SEASONALITY_ENABLED:

        weights = np.array([
            1 + seasonality_sensitivity * (
                NORMALIZED_MONTHLY_SEASONALITY[d.month] - 1
            )
            for d in active_dates
        ], dtype=float)

    else:
        weights = np.ones(len(active_dates))

    if not np.isfinite(weights).all() or (weights <= 0).any():
        raise ValueError("Invalid seasonal weights.")

    return weights / weights.sum()


def generate_order_dates(
    acquisition_date: date,
    churn_date: date | None,
    year: int,
    order_count: int,
    seasonality_sensitivity: float,
    rng: np.random.Generator,
) -> list[date]:
    """Sample order dates within the active customer period."""

    if order_count < 0:
        raise ValueError("Invalid order count.")

    if order_count == 0:
        return []

    active_dates = generate_active_dates(
        acquisition_date,
        churn_date,
        year,
    )

    if not active_dates:
        raise ValueError("No eligible order dates.")

    if (
        not ORDER_ALLOW_SAME_DAY
        and order_count > len(active_dates)
    ):
        raise ValueError("Insufficient unique order dates.")

    probabilities = calculate_date_probabilities(
        active_dates,
        seasonality_sensitivity,
    )

    indices = rng.choice(
        len(active_dates),
        size=order_count,
        replace=ORDER_ALLOW_SAME_DAY,
        p=probabilities,
    )

    return sorted(
        active_dates[int(i)]
        for i in indices
    )