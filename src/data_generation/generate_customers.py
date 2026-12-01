
"""Generate synthetic customer master data."""

from datetime import date, timedelta
from pathlib import Path
from random import Random

import pandas as pd
from faker import Faker

from config.settings import (
    RANDOM_SEED,
    FAKER_LOCALE,
    RAW_DATA_DIR,
    START_DATE,
    INITIAL_CUSTOMER_COUNT,
    N_SALES_REPS,
    CUSTOMER_NAME_TRANSLITERATION_ENABLED,
    INITIAL_CHANNEL_CUSTOMER_COUNTS,
    INITIAL_CUSTOMER_ACQUISITION_DATE_MIN,
    INITIAL_CUSTOMER_ACQUISITION_DATE_MAX,
    KEY_ACCOUNT_ASSIGNMENTS,
)

from config.geographic_catalog import (
    GEOGRAPHIC_CATALOG,
    REGION_CHANNEL_TARGETS_2025,
)

from src.data_generation.generate_channels import CHANNEL_IDS
from src.data_generation.customer_names import generate_customer_name


CHANNEL_ORDER = (
    "Pharmacies",
    "E-shops",
    "Wholesalers",
    "Retail Chains",
)


def generate_acquisition_date(rng: Random) -> date:
    """Generate an initial customer acquisition date."""

    days = (
        INITIAL_CUSTOMER_ACQUISITION_DATE_MAX
        - INITIAL_CUSTOMER_ACQUISITION_DATE_MIN
    ).days

    return INITIAL_CUSTOMER_ACQUISITION_DATE_MIN + timedelta(
        days=rng.randint(0, days)
    )

def generate_customer_location(
    channel: str,
    rng: Random,
    target_region: str | None = None,
) -> tuple[str, str, str, int]:
    """Generate location and assign a sales representative."""

    if target_region is None:

        channel_index = CHANNEL_ORDER.index(channel)

        regions = list(REGION_CHANNEL_TARGETS_2025)

        weights = [
            REGION_CHANNEL_TARGETS_2025[region][channel_index]
            for region in regions
        ]

        region = rng.choices(
            regions,
            weights=weights,
            k=1,
        )[0]

    else:
        region = target_region

        if region not in GEOGRAPHIC_CATALOG:
            raise ValueError(f"Unknown region: {region}")

    city, postal_code, area_rep_code = rng.choice(
        GEOGRAPHIC_CATALOG[region]
    )

    if channel == "Pharmacies":
        rep_code = area_rep_code
    else:
        rep_code = next(
            code
            for code, assigned_channel
            in KEY_ACCOUNT_ASSIGNMENTS.items()
            if assigned_channel == channel
        )

    sales_rep_id = int(rep_code[2:])

    return region, city, postal_code, sales_rep_id

def generate_customer_record(
    customer_id: int,
    channel: str,
    acquisition_date: date,
    fake: Faker,
    rng: Random,
    used_names: set[str],
    target_region: str | None = None,
) -> dict:
    """Generate an individual customer record."""

    region, city, postal_code, sales_rep_id = (
        generate_customer_location(
            channel,
            rng,
            target_region=target_region,
        )
    )

    return {
        "customer_id": customer_id,
        "customer_name": generate_customer_name(
            channel, fake, rng, used_names
        ),
        "channel_id": CHANNEL_IDS[channel],
        "sales_rep_id": sales_rep_id,
        "region": region,
        "city": city,
        "postal_code": postal_code,
        "acquisition_date": acquisition_date,
    }


def generate_customers(
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Generate the initial customer population."""

    rng = Random(seed)

    fake = Faker(FAKER_LOCALE)
    fake.seed_instance(seed)

    used_names = set()
    records = []
    customer_id = 1

    for channel, count in INITIAL_CHANNEL_CUSTOMER_COUNTS.items():

        for _ in range(count):

            record = generate_customer_record(
                customer_id=customer_id,
                channel=channel,
                acquisition_date=generate_acquisition_date(rng),
                fake=fake,
                rng=rng,
                used_names=used_names,
            )

            records.append(record)
            customer_id += 1

    return pd.DataFrame(records)

def validate_customers(df: pd.DataFrame) -> None:
    """Validate initial customer master data."""

    expected_columns = [
        "customer_id",
        "customer_name",
        "channel_id",
        "sales_rep_id",
        "region",
        "city",
        "postal_code",
        "acquisition_date",
    ]

    if list(df.columns) != expected_columns:
        raise ValueError("Invalid customer table columns.")

    if len(df) != INITIAL_CUSTOMER_COUNT:
        raise ValueError("Invalid initial customer count.")

    if df.isna().any().any():
        raise ValueError("Missing customer values.")

    for column in ("customer_id", "channel_id", "sales_rep_id"):
        if not pd.api.types.is_integer_dtype(df[column]):
            raise ValueError(f"{column} must contain integers.")

    if not df["customer_id"].is_unique:
        raise ValueError("Duplicate customer IDs.")

    if set(df["customer_id"]) != set(
        range(1, INITIAL_CUSTOMER_COUNT + 1)
    ):
        raise ValueError("Invalid customer IDs.")

    text_limits = {
        "customer_name": 150,
        "region": 50,
        "city": 80,
        "postal_code": 10,
    }

    for column, limit in text_limits.items():
        if not df[column].map(
            lambda x: isinstance(x, str)
            and bool(x.strip())
            and len(x) <= limit
        ).all():
            raise ValueError(f"Invalid text in {column}.")

    if not df["customer_name"].str.casefold().is_unique:
        raise ValueError("Duplicate customer names.")

    if CUSTOMER_NAME_TRANSLITERATION_ENABLED:
        if not df["customer_name"].map(str.isascii).all():
            raise ValueError("Non-ASCII customer names.")

    expected_channels = {
        CHANNEL_IDS[channel]: count
        for channel, count
        in INITIAL_CHANNEL_CUSTOMER_COUNTS.items()
    }

    if df["channel_id"].value_counts().to_dict() != expected_channels:
        raise ValueError("Invalid channel distribution.")

    if not df["sales_rep_id"].between(1, N_SALES_REPS).all():
        raise ValueError("Invalid sales representative IDs.")

    if not df["region"].isin(GEOGRAPHIC_CATALOG).all():
        raise ValueError("Invalid customer regions.")

    if not df["postal_code"].str.fullmatch(r"[0-9]{5}").all():
        raise ValueError("Invalid postal codes.")

    if not df["acquisition_date"].map(
        lambda x: type(x) is date
    ).all():
        raise ValueError("Invalid acquisition date type.")

    if not df["acquisition_date"].between(
        INITIAL_CUSTOMER_ACQUISITION_DATE_MIN,
        INITIAL_CUSTOMER_ACQUISITION_DATE_MAX,
    ).all():
        raise ValueError("Invalid acquisition date range.")

    if not df["acquisition_date"].lt(START_DATE).all():
        raise ValueError("Initial customers must exist before simulation.")

    channel_lookup = {
        channel_id: channel
        for channel, channel_id in CHANNEL_IDS.items()
    }

    kam_lookup = {
        channel: int(code[2:])
        for code, channel in KEY_ACCOUNT_ASSIGNMENTS.items()
    }

    for row in df.itertuples(index=False):

        valid_locations = {
            (city, postal)
            for city, postal, rep
            in GEOGRAPHIC_CATALOG[row.region]
        }

        if (row.city, row.postal_code) not in valid_locations:
            raise ValueError(
                f"Invalid location for customer {row.customer_id}."
            )

        channel = channel_lookup[row.channel_id]

        if channel == "Pharmacies":
            valid_reps = {
                int(rep[2:])
                for city, postal, rep
                in GEOGRAPHIC_CATALOG[row.region]
                if city == row.city
                and postal == row.postal_code
            }

            if row.sales_rep_id not in valid_reps:
                raise ValueError(
                    f"Invalid pharmacy representative for customer "
                    f"{row.customer_id}."
                )

        elif row.sales_rep_id != kam_lookup[channel]:
            raise ValueError(
                f"Invalid Key Account Manager for customer "
                f"{row.customer_id}."
            )

def export_customers(
    df: pd.DataFrame,
    output_dir: Path = RAW_DATA_DIR,
) -> Path:
    """Validate and export initial customer master data."""

    validate_customers(df)

    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "customers.csv"

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
    )

    return output_path

def main() -> None:
    """Run initial customer generation and export."""

    df = generate_customers()
    output_path = export_customers(df)

    print("Customers generated and validated successfully.")
    print(f"Total customers: {len(df)}")

    print("\nChannel distribution:")
    print(df["channel_id"].value_counts().sort_index())

    print("\nRegional distribution:")
    print(df["region"].value_counts())

    print(f"\nOutput file: {output_path}")


if __name__ == "__main__":
    main()