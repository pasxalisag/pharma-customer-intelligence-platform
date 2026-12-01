
"""Simulate customer lifecycle across the business period."""

import pandas as pd
from pathlib import Path

from config.geographic_catalog import (
    REGION_CHANNEL_TARGETS_2025,
)

from config.settings import (
    RANDOM_SEED,
    START_DATE,
    RAW_DATA_DIR,
    INITIAL_CUSTOMER_COUNT,
    END_DATE,
    ACTIVE_CUSTOMER_TARGETS,
    CHANNEL_CUSTOMER_TARGETS,
    ENFORCE_FINAL_REGION_CHANNEL_TARGETS,
)

from src.data_generation.generate_channels import CHANNEL_IDS

from src.data_generation.generate_customers import (
    generate_customers,
)

from src.data_generation.generate_customer_behavior import (
    generate_customer_behavior,
    validate_customer_behavior,
    validate_behavior_correlations,
)

from src.data_generation.generate_churn import (
    generate_churn,
)

from src.data_generation.generate_acquisitions import (
    generate_acquisitions,
)

from src.data_generation.plan_geography import (
    plan_geographic_targets,
)

def simulate_customer_lifecycle(
    seed: int = RANDOM_SEED,
) -> dict:
    """Simulate annual customer acquisition and churn."""

    all_customers = generate_customers(seed)
    active_customers = all_customers.copy()

    geographic_plan = None

    if ENFORCE_FINAL_REGION_CHANNEL_TARGETS:

        geographic_plan = plan_geographic_targets(
            all_customers
        )

        if not geographic_plan["feasible"].all():
            raise ValueError("Infeasible geographic plan.")

    behavior = generate_customer_behavior(
        all_customers, seed
    )

    churn_history = []
    annual_summary = []

    for year in range(
        START_DATE.year,
        END_DATE.year + 1,
    ):

        opening_count = len(active_customers)

        churn = generate_churn(
            active_customers,
            behavior,
            year,
            seed,
            geographic_plan=geographic_plan,
        )

        acquisitions = generate_acquisitions(
            all_customers,
            active_customers,
            churn,
            year,
            seed,
            geographic_plan=geographic_plan,
        )

        active_customers = active_customers[
            ~active_customers["customer_id"].isin(
                churn["customer_id"]
            )
        ].copy()

        active_customers = pd.concat(
            [active_customers, acquisitions],
            ignore_index=True,
        )

        all_customers = pd.concat(
            [all_customers, acquisitions],
            ignore_index=True,
        )

        if not acquisitions.empty:

            new_behavior = generate_customer_behavior(
                acquisitions,
                seed=seed + year,
            )

            behavior = pd.concat(
                [behavior, new_behavior],
                ignore_index=True,
            )

        churn_history.append(churn)

        closing_count = len(active_customers)

        if closing_count != ACTIVE_CUSTOMER_TARGETS[year]:
            raise ValueError(
                f"Annual customer target mismatch: {year}"
            )

        for channel, channel_id in CHANNEL_IDS.items():

            observed = (
                active_customers["channel_id"] == channel_id
            ).sum()

            expected = CHANNEL_CUSTOMER_TARGETS[year][channel]

            if observed != expected:
                raise ValueError(
                    f"Channel target mismatch: {year}, {channel}"
                )

        annual_summary.append({
            "year": year,
            "opening_customers": opening_count,
            "churned_customers": len(churn),
            "acquired_customers": len(acquisitions),
            "closing_customers": closing_count,
        })

        if geographic_plan is not None:

            annual_plan = geographic_plan[
                geographic_plan["year"] == year
            ]

            for row in annual_plan.itertuples():

                observed = (
                    (active_customers["region"] == row.region)
                    & (
                        active_customers["channel_id"]
                        == CHANNEL_IDS[row.channel]
                    )
                ).sum()

                if observed != row.target:
                    raise ValueError(
                        f"Geographic target mismatch: "
                        f"{year}, {row.region}, {row.channel}"
                    )

    churn_history = pd.concat(
        churn_history,
        ignore_index=True,
    )

    lifecycle = all_customers[
        ["customer_id", "acquisition_date"]
    ].merge(
        churn_history[["customer_id", "churn_date"]],
        on="customer_id",
        how="left",
        validate="one_to_one",
    )

    lifecycle["status"] = (
        lifecycle["churn_date"]
        .isna()
        .map({True: "Active", False: "Churned"})
    )
    validate_customer_behavior(
        behavior,
        all_customers,
    )

    validate_behavior_correlations(behavior)
    return {
        "customers": all_customers,
        "active_customers": active_customers,
        "customer_behavior": behavior,
        "churn_history": churn_history,
        "customer_lifecycle": lifecycle,
        "annual_summary": pd.DataFrame(annual_summary),
    }

def validate_customer_lifecycle(results: dict) -> None:
    """Validate customer lifecycle consistency."""

    customers = results["customers"]
    active = results["active_customers"]
    churn = results["churn_history"]
    lifecycle = results["customer_lifecycle"]
    behavior = results["customer_behavior"]
    summary = results["annual_summary"]

    for dataset in (customers, active, churn, lifecycle, behavior):
        if not dataset["customer_id"].is_unique:
            raise ValueError("Duplicate customer IDs.")

    if customers.isna().any().any():
        raise ValueError("Missing customer data.")

    if not customers["customer_name"].str.casefold().is_unique:
        raise ValueError("Duplicate customer names.")

    customer_ids = set(customers["customer_id"])
    active_ids = set(active["customer_id"])
    churn_ids = set(churn["customer_id"])

    if active_ids & churn_ids:
        raise ValueError("Active and churned customer overlap.")

    if active_ids | churn_ids != customer_ids:
        raise ValueError("Customer population mismatch.")

    if set(lifecycle["customer_id"]) != customer_ids:
        raise ValueError("Lifecycle coverage mismatch.")

    if set(lifecycle.loc[
        lifecycle["status"] == "Active", "customer_id"
    ]) != active_ids:
        raise ValueError("Active status mismatch.")

    if set(lifecycle.loc[
        lifecycle["status"] == "Churned", "customer_id"
    ]) != churn_ids:
        raise ValueError("Churn status mismatch.")

    acquisition_dates = pd.to_datetime(
        lifecycle["acquisition_date"]
    )

    churn_dates = pd.to_datetime(
        lifecycle["churn_date"]
    )

    if acquisition_dates.isna().any():
        raise ValueError("Missing acquisition dates.")

    if (acquisition_dates > pd.Timestamp(END_DATE)).any():
        raise ValueError("Invalid acquisition dates.")

    churned = lifecycle["status"] == "Churned"

    if churn_dates.isna().ne(~churned).any():
        raise ValueError("Invalid churn date coverage.")

    if (
        churn_dates[churned]
        <= acquisition_dates[churned]
    ).any():
        raise ValueError("Invalid lifecycle chronology.")

    if not churn_dates[churned].between(
        pd.Timestamp(START_DATE),
        pd.Timestamp(END_DATE),
    ).all():
        raise ValueError("Churn outside simulation period.")

    previous_count = INITIAL_CUSTOMER_COUNT

    for year, target in ACTIVE_CUSTOMER_TARGETS.items():

        year_end = pd.Timestamp(year, 12, 31)

        active_mask = (
            (acquisition_dates <= year_end)
            & (churn_dates.isna() | (churn_dates > year_end))
        )

        if active_mask.sum() != target:
            raise ValueError(f"Annual target mismatch: {year}")

        annual_ids = lifecycle.loc[
            active_mask, "customer_id"
        ]

        annual_customers = customers[
            customers["customer_id"].isin(annual_ids)
        ]

        for channel, channel_id in CHANNEL_IDS.items():
            observed = (
                annual_customers["channel_id"] == channel_id
            ).sum()

            if observed != CHANNEL_CUSTOMER_TARGETS[year][channel]:
                raise ValueError(
                    f"Channel target mismatch: {year}, {channel}"
                )

        row = summary.loc[summary["year"] == year]

        if len(row) != 1:
            raise ValueError("Invalid annual summary.")

        row = row.iloc[0]

        acquired = (acquisition_dates.dt.year == year).sum()
        lost = (churn_dates.dt.year == year).sum()

        if (
            row["opening_customers"] != previous_count
            or row["acquired_customers"] != acquired
            or row["churned_customers"] != lost
            or row["closing_customers"] != target
            or previous_count + acquired - lost != target
        ):
            raise ValueError("Annual summary mismatch.")

        previous_count = target

        if ENFORCE_FINAL_REGION_CHANNEL_TARGETS:

            for region, targets in REGION_CHANNEL_TARGETS_2025.items():

                for channel, channel_id in CHANNEL_IDS.items():

                    observed = (
                        (active["region"] == region)
                        & (active["channel_id"] == channel_id)
                    ).sum()

                    expected = targets[channel_id - 1]

                if observed != expected:
                    raise ValueError(
                        f"Final geographic mismatch: "
                        f"{region}, {channel}"
                    )

    validate_customer_behavior(behavior, customers)
    validate_behavior_correlations(behavior)

def export_customer_lifecycle(
    results: dict,
    output_dir: Path = RAW_DATA_DIR,
) -> dict:
    """Validate and export lifecycle datasets."""

    validate_customer_lifecycle(results)

    output_dir.mkdir(parents=True, exist_ok=True)

    paths = {}

    for name, dataset in results.items():

        path = output_dir / f"{name}.csv"

        dataset.to_csv(
            path,
            index=False,
            encoding="utf-8",
            float_format="%.12f",
        )

        paths[name] = path

    return paths

def main() -> None:

    results = simulate_customer_lifecycle()

    print(results["annual_summary"].to_string(index=False))

    print("\nDataset shapes:")

    for name, dataset in results.items():
        print(f"{name}: {dataset.shape}")

    paths = export_customer_lifecycle(results)

    print("\nLifecycle validation passed.")

    for name, path in paths.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()