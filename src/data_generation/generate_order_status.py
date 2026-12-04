
"""Generate order statuses with temporal constraints."""

from datetime import date

import numpy as np

from config.settings import (
    RANDOM_SEED,
    START_DATE,
    END_DATE,
    ORDER_STATUS_DISTRIBUTION,
    ORDER_PENDING_WINDOW_DAYS,
)


def generate_order_statuses(
    order_dates: list[date],
    rng: np.random.Generator,
    seed: int = RANDOM_SEED,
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

    years = np.array([d.year for d in order_dates])

    for year in sorted(set(years)):

            annual_rng = np.random.default_rng(
                np.random.SeedSequence([seed, int(year), 200])
            )

            annual_count = int((years == year).sum())

            annual_cancelled_count = int(
                annual_count
                * ORDER_STATUS_DISTRIBUTION["Cancelled"]
                + 0.5
            )

            eligible = np.flatnonzero(
                (years == year) & (statuses == "Completed")
            )

            cancelled_indices = annual_rng.choice(
                eligible,
                size=annual_cancelled_count,
                replace=False,
            )

            statuses[cancelled_indices] = "Cancelled"

    return statuses.tolist()