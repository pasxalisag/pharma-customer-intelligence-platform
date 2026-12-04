
"""Generate order statuses with temporal constraints."""

from datetime import date

import numpy as np

from config.settings import (
    START_DATE,
    END_DATE,
    ORDER_STATUS_DISTRIBUTION,
    ORDER_PENDING_WINDOW_DAYS,
)


def generate_order_statuses(
    order_dates: list[date],
    rng: np.random.Generator,
) -> list[str]:
    """Assign order statuses across the simulation period."""

    if not order_dates:
        return []

    if any(
        not START_DATE <= d <= END_DATE
        for d in order_dates
    ):
        raise ValueError("Invalid order date.")

    total = len(order_dates)

    cancelled_count = int(
        total * ORDER_STATUS_DISTRIBUTION["Cancelled"] + 0.5
    )

    pending_count = int(
        total * ORDER_STATUS_DISTRIBUTION["Pending"] + 0.5
    )

    statuses = np.full(
        total,
        "Completed",
        dtype=object,
    )

    pending_eligible = np.array([
        i for i, d in enumerate(order_dates)
        if (END_DATE - d).days < ORDER_PENDING_WINDOW_DAYS
    ], dtype=int)

    if pending_count > len(pending_eligible):
        raise ValueError("Insufficient pending-eligible orders.")

    pending_indices = rng.choice(
        pending_eligible,
        size=pending_count,
        replace=False,
    )

    statuses[pending_indices] = "Pending"

    cancelled_eligible = np.flatnonzero(
        statuses == "Completed"
    )

    cancelled_indices = rng.choice(
        cancelled_eligible,
        size=cancelled_count,
        replace=False,
    )

    statuses[cancelled_indices] = "Cancelled"

    return statuses.tolist()