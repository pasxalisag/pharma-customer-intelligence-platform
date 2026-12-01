
"""Analyze geographic customer target deviations."""

import pandas as pd

from config.geographic_catalog import (
    REGION_CHANNEL_TARGETS_2025,
)

from src.data_generation.generate_channels import CHANNEL_IDS

from src.data_generation.simulate_customer_lifecycle import (
    simulate_customer_lifecycle,
)


def analyze_geographic_targets(
    active_customers: pd.DataFrame,
) -> pd.DataFrame:

    records = []

    for region, targets in REGION_CHANNEL_TARGETS_2025.items():

        for channel, channel_id in CHANNEL_IDS.items():

            target = targets[channel_id - 1]

            actual = int(
                (
                    (active_customers["region"] == region)
                    & (active_customers["channel_id"] == channel_id)
                ).sum()
            )

            records.append({
                "region": region,
                "channel": channel,
                "target": target,
                "actual": actual,
                "deviation": actual - target,
            })

    return pd.DataFrame(records)


def main() -> None:

    results = simulate_customer_lifecycle()

    report = analyze_geographic_targets(
        results["active_customers"]
    )

    print(report.to_string(index=False))

    print("\nTotal target:", report["target"].sum())
    print("Total actual:", report["actual"].sum())

    print(
        "Absolute deviation:",
        report["deviation"].abs().sum(),
    )

    print(
        "Mismatched combinations:",
        (report["deviation"] != 0).sum(),
    )

    print(
        "Minimum required reallocations:",
        report["deviation"].abs().sum() // 2,
    )


if __name__ == "__main__":
    main()
