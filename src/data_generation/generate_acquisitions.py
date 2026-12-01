
"""Generate annual customer acquisitions."""

from datetime import date, timedelta
from random import Random

import pandas as pd
from faker import Faker

from config.settings import (
    RANDOM_SEED,
    FAKER_LOCALE,
    CHANNEL_CUSTOMER_TARGETS,
    ACQUISITION_DATE_DISTRIBUTION,
)

from src.data_generation.generate_channels import CHANNEL_IDS

from src.data_generation.generate_customers import (
    generate_customer_record,
)


def calculate_acquisition_count(
    active_count: int,
    churn_count: int,
    target_count: int,
) -> int:
    """Calculate required customer acquisitions."""

    count = target_count - active_count + churn_count

    if count < 0:
        raise ValueError("Negative acquisition requirement.")

    return count


def generate_acquisition_date(
    year: int,
    rng: Random,
) -> date:
    """Generate an acquisition date within the year."""

    if ACQUISITION_DATE_DISTRIBUTION != "uniform":
        raise ValueError(
            "Unsupported acquisition date distribution."
        )

    start = date(year, 1, 1)
    end = date(year, 12, 31)

    return start + timedelta(
        days=rng.randint(0, (end - start).days)
    )


def generate_acquisitions(
    all_customers: pd.DataFrame,
    active_customers: pd.DataFrame,
    churn: pd.DataFrame,
    year: int,
    seed: int = RANDOM_SEED,
    geographic_plan: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Generate new customers by annual channel targets."""

    rng = Random(seed + year)

    fake = Faker(FAKER_LOCALE)
    fake.seed_instance(seed + year)

    used_names = {
        name.casefold()
        for name in all_customers["customer_name"]
    }

    next_id = int(all_customers["customer_id"].max()) + 1

    records = []

    for channel, channel_id in CHANNEL_IDS.items():

        active_count = int(
            (active_customers["channel_id"] == channel_id).sum()
        )

        churn_count = int(
            (churn["channel_id"] == channel_id).sum()
        )

        target_count = CHANNEL_CUSTOMER_TARGETS[year][channel]

        acquisition_count = calculate_acquisition_count(
            active_count,
            churn_count,
            target_count,
        )

        acquisition_regions = []

        if geographic_plan is not None:

            constraints = geographic_plan[
                (geographic_plan["year"] == year)
                & (geographic_plan["channel"] == channel)
            ]

            if constraints.empty:
                raise ValueError("Missing geographic targets.")

            survivors = active_customers[
                (active_customers["channel_id"] == channel_id)
                & ~active_customers["customer_id"].isin(
                    churn["customer_id"]
                )
            ]

            for row in constraints.itertuples():

                regional_count = int(
                    (survivors["region"] == row.region).sum()
                )

                required = row.target - regional_count

                if required < 0:
                    raise ValueError(
                        f"Regional population exceeds target: "
                        f"{row.region}, {channel}"
                    )

                acquisition_regions.extend(
                    [row.region] * required
                )

            if len(acquisition_regions) != acquisition_count:
                raise ValueError(
                    "Geographic acquisition count mismatch."
                )

            rng.shuffle(acquisition_regions)

        else:
            acquisition_regions = [None] * acquisition_count

        for region in acquisition_regions:

            acquisition_date = generate_acquisition_date(
                year, rng
            )

            record = generate_customer_record(
                customer_id=next_id,
                channel=channel,
                acquisition_date=acquisition_date,
                fake=fake,
                rng=rng,
                used_names=used_names,
                target_region=region,
            )

            records.append(record)

            next_id += 1



    return pd.DataFrame(
        records,
        columns=all_customers.columns,
    )
