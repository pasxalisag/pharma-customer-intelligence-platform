
"""Simulate weighted customer churn."""

from datetime import date, timedelta

import numpy as np
import pandas as pd

from config.settings import (
    RANDOM_SEED,
    CHANNEL_CONFIG,
    CHURN_SELECTION_METHOD,
    CHURN_PROPENSITY_POWER,
    CHURN_MIN_WEIGHT,
    CHURN_ELIGIBLE_NEW_CUSTOMERS,
    CHURN_DATE_DISTRIBUTION,
)

from src.data_generation.generate_channels import CHANNEL_IDS


def calculate_churn_count(
    customer_count: int,
    channel: str,
) -> int:
    """Calculate annual churn count by channel."""

    churn_rate = CHANNEL_CONFIG[channel]["annual_churn_rate"]

    return int(np.floor(customer_count * churn_rate + 0.5))


def generate_churn_date(
    year: int,
    rng: np.random.Generator,
) -> date:
    """Generate a churn date within the simulation year."""

    if CHURN_DATE_DISTRIBUTION != "uniform":
        raise ValueError("Unsupported churn date distribution.")

    start = date(year, 1, 1)
    end = date(year, 12, 31)

    days = (end - start).days

    return start + timedelta(
        days=int(rng.integers(0, days + 1))
    )

def select_weighted_customers(
    eligible: pd.DataFrame,
    count: int,
    rng: np.random.Generator,
) -> np.ndarray:
    """Select customers using weighted sampling."""

    if count < 0 or count > len(eligible):
        raise ValueError("Invalid churn selection count.")

    if count == 0:
        return np.array([], dtype=int)

    eligible = eligible.sort_values("customer_id")

    weights = np.maximum(
        eligible["churn_propensity"].to_numpy()
        ** CHURN_PROPENSITY_POWER,
        CHURN_MIN_WEIGHT,
    )

    return rng.choice(
        eligible["customer_id"].to_numpy(),
        size=count,
        replace=False,
        p=weights / weights.sum(),
    )

def generate_churn(
    active_customers: pd.DataFrame,
    behavior: pd.DataFrame,
    year: int,
    seed: int = RANDOM_SEED,
    geographic_plan: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Select customers for annual churn."""

    if CHURN_SELECTION_METHOD != "weighted":
        raise ValueError("Unsupported churn selection method.")

    rng = np.random.default_rng(
        np.random.SeedSequence([seed, year])
    )

    population = active_customers.merge(
        behavior[["customer_id", "churn_propensity"]],
        on="customer_id",
        how="left",
        validate="one_to_one",
    )

    propensity = population["churn_propensity"]

    if (
        propensity.isna().any()
        or not np.isfinite(propensity).all()
        or not propensity.between(0, 1).all()
    ):
        raise ValueError("Invalid churn propensity.")

    if not CHURN_ELIGIBLE_NEW_CUSTOMERS:
        population = population[
            pd.to_datetime(population["acquisition_date"])
            .dt.year < year
        ]

    records = []

    for channel, channel_id in CHANNEL_IDS.items():

        eligible = population[
            population["channel_id"] == channel_id
        ].sort_values("customer_id")

        churn_count = calculate_churn_count(
            len(eligible),
            channel,
        )

        if churn_count == 0:
            continue

        selected_ids = []

        if geographic_plan is not None:

            constraints = geographic_plan[
                (geographic_plan["year"] == year)
                & (geographic_plan["channel"] == channel)
            ]

            if constraints.empty:
                raise ValueError("Missing geographic constraints.")

            if not constraints["feasible"].all():
                raise ValueError("Infeasible geographic plan.")

            for row in constraints.itertuples():

                regional_population = eligible[
                    eligible["region"] == row.region
                ]

                minimum_churn = max(
                    0,
                    len(regional_population) - row.target,
                )

                regional_ids = select_weighted_customers(
                    regional_population,
                    minimum_churn,
                    rng,
                )

                selected_ids.extend(regional_ids.tolist())

        remaining_count = churn_count - len(selected_ids)

        if remaining_count < 0:
            raise ValueError("Geographic churn budget exceeded.")

        remaining_population = eligible[
            ~eligible["customer_id"].isin(selected_ids)
        ]

        additional_ids = select_weighted_customers(
            remaining_population,
            remaining_count,
            rng,
        )

        selected_ids.extend(additional_ids.tolist())


        for customer_id in selected_ids:
            records.append({
                "customer_id": int(customer_id),
                "channel_id": channel_id,
                "churn_date": generate_churn_date(year, rng),
                "churn_year": year,
            })

    return pd.DataFrame(
        records,
        columns=[
            "customer_id",
            "channel_id",
            "churn_date",
            "churn_year",
        ],
    )
