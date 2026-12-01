
"""Plan feasible multi-year geographic customer targets."""

import numpy as np
import pandas as pd

from config.settings import (
    ACTIVE_CUSTOMER_TARGETS,
    CHANNEL_CUSTOMER_TARGETS,
)

from config.geographic_catalog import (
    REGION_CHANNEL_TARGETS_2025,
)

from src.data_generation.generate_channels import CHANNEL_IDS

from src.data_generation.generate_customers import (
    generate_customers,
)

from src.data_generation.generate_churn import (
    calculate_churn_count,
)


def allocate_integer_targets(
    values: np.ndarray,
    total: int,
) -> np.ndarray:
    """Allocate integer targets using largest remainders."""

    allocated = np.floor(values).astype(int)

    remaining = total - allocated.sum()

    if remaining < 0 or remaining > len(values):
        raise ValueError("Invalid allocation.")

    fractions = values - allocated

    indices = np.argsort(
        -fractions,
        kind="stable",
    )

    allocated[indices[:remaining]] += 1

    return allocated


def plan_geographic_targets(
    initial_customers: pd.DataFrame,
) -> pd.DataFrame:
    """Plan annual regional targets by sales channel."""

    records = []

    regions = list(REGION_CHANNEL_TARGETS_2025)
    years = sorted(ACTIVE_CUSTOMER_TARGETS)

    for channel, channel_id in CHANNEL_IDS.items():

        population = initial_customers[
            initial_customers["channel_id"] == channel_id
        ]

        opening = np.array([
            (population["region"] == region).sum()
            for region in regions
        ], dtype=int)

        final_targets = np.array([
            REGION_CHANNEL_TARGETS_2025[region][channel_id - 1]
            for region in regions
        ], dtype=int)

        previous = opening.copy()

        for step, year in enumerate(years, start=1):

            annual_total = CHANNEL_CUSTOMER_TARGETS[year][channel]

            progress = step / len(years)

            interpolated = (
                opening * (1 - progress)
                + final_targets * progress
            )

            scaled = (
                interpolated
                / interpolated.sum()
                * annual_total
            )

            targets = allocate_integer_targets(
                scaled,
                annual_total,
            )

            minimum_churn = np.maximum(
                previous - targets,
                0,
            )

            churn_budget = calculate_churn_count(
                int(previous.sum()),
                channel,
            )

            feasible = minimum_churn.sum() <= churn_budget

            for i, region in enumerate(regions):

                records.append({
                    "year": year,
                    "region": region,
                    "channel": channel,
                    "opening": int(previous[i]),
                    "target": int(targets[i]),
                    "minimum_churn": int(minimum_churn[i]),
                    "churn_budget": churn_budget,
                    "feasible": bool(feasible),
                })

            previous = targets.copy()

    return pd.DataFrame(records)


def main() -> None:

    customers = generate_customers()

    plan = plan_geographic_targets(customers)

    report = plan.groupby(
        ["year", "channel"]
    ).agg(
        opening=("opening", "sum"),
        target=("target", "sum"),
        minimum_churn=("minimum_churn", "sum"),
        churn_budget=("churn_budget", "first"),
        feasible=("feasible", "all"),
    )

    print(report.to_string())

    print("\nPlan shape:", plan.shape)

    print(
        "All combinations feasible:",
        plan["feasible"].all(),
    )


if __name__ == "__main__":
    main()
