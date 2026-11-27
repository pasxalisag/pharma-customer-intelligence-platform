
"""Generate synthetic sales representatives reference data."""

from datetime import date, timedelta
from pathlib import Path
from random import Random

import pandas as pd
from faker import Faker

from config.settings import (
    RANDOM_SEED,
    START_DATE,
    FAKER_LOCALE,
    NAME_TRANSLITERATION_ENABLED,
    N_SALES_REPS,
    N_AREA_SALES_REPS,
    N_KEY_ACCOUNT_MANAGERS,
    AREA_SALES_TERRITORIES,
    KEY_ACCOUNT_ASSIGNMENTS,
    SALES_REP_GENDER_COUNTS,
    SALES_REP_HIRE_DATE_MIN,
    SALES_REP_HIRE_DATE_MAX,
    SALES_REP_IS_ACTIVE,
    SALES_REP_ROLE_AREA,
    SALES_REP_ROLE_KAM,
    RAW_DATA_DIR,
)

from src.utils.text_utils import normalize_name


def validate_configuration() -> None:
    """Validate sales representative generation settings."""

    if N_AREA_SALES_REPS + N_KEY_ACCOUNT_MANAGERS != N_SALES_REPS:
        raise ValueError("Invalid sales representative totals.")

    if len(AREA_SALES_TERRITORIES) != N_AREA_SALES_REPS:
        raise ValueError("Invalid number of area sales territories.")

    if len(KEY_ACCOUNT_ASSIGNMENTS) != N_KEY_ACCOUNT_MANAGERS:
        raise ValueError("Invalid number of key account assignments.")

    if not set(AREA_SALES_TERRITORIES).isdisjoint(
        KEY_ACCOUNT_ASSIGNMENTS
    ):
        raise ValueError("Duplicate sales representative codes.")

    expected_codes = {
        f"SR{number:03d}"
        for number in range(1, N_SALES_REPS + 1)
    }

    actual_codes = (
        set(AREA_SALES_TERRITORIES)
        | set(KEY_ACCOUNT_ASSIGNMENTS)
    )

    if actual_codes != expected_codes:
        raise ValueError("Invalid sales representative codes.")

    if set(SALES_REP_GENDER_COUNTS) != {"Male", "Female"}:
        raise ValueError("Invalid gender configuration keys.")

    if any(
        type(count) is not int or count < 0
        for count in SALES_REP_GENDER_COUNTS.values()
    ):
        raise ValueError("Gender counts must be non-negative integers.")

    if sum(SALES_REP_GENDER_COUNTS.values()) != N_SALES_REPS:
        raise ValueError("Gender counts do not match sales rep totals.")

    if not (
        SALES_REP_HIRE_DATE_MIN
        <= SALES_REP_HIRE_DATE_MAX
        < START_DATE
    ):
        raise ValueError("Invalid sales representative hiring dates.")

    if SALES_REP_IS_ACTIVE is not True:
        raise ValueError("The simulation requires active sales reps.")


def build_sales_rep_assignments() -> list[dict[str, str]]:
    """Build sales roles and territory assignments."""

    assignments = []

    for rep_code, config in AREA_SALES_TERRITORIES.items():
        assignments.append(
            {
                "rep_code": rep_code,
                "sales_role": SALES_REP_ROLE_AREA,
                "territory": config["territory"],
            }
        )

    for rep_code, channel in KEY_ACCOUNT_ASSIGNMENTS.items():
        assignments.append(
            {
                "rep_code": rep_code,
                "sales_role": SALES_REP_ROLE_KAM,
                "territory": channel,
            }
        )

    return sorted(
        assignments,
        key=lambda record: int(record["rep_code"][2:]),
    )


def generate_gender_sequence(rng: Random) -> list[str]:
    """Generate a reproducibly shuffled gender sequence."""

    genders = []

    for gender, count in SALES_REP_GENDER_COUNTS.items():
        genders.extend([gender] * count)

    rng.shuffle(genders)

    return genders


def generate_hire_date(rng: Random) -> date:
    """Generate a hiring date within the configured period."""

    date_range = (
        SALES_REP_HIRE_DATE_MAX - SALES_REP_HIRE_DATE_MIN
    ).days

    random_days = rng.randint(0, date_range)

    return SALES_REP_HIRE_DATE_MIN + timedelta(days=random_days)


def generate_sales_reps(
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Generate the synthetic sales representatives table."""

    validate_configuration()

    rng = Random(seed)

    fake = Faker(FAKER_LOCALE)
    fake.seed_instance(seed)

    assignments = build_sales_rep_assignments()
    genders = generate_gender_sequence(rng)

    records = []

    for assignment, gender in zip(
        assignments,
        genders,
        strict=True,
    ):
        rep_code = assignment["rep_code"]

        sales_rep_id = int(rep_code[2:])

        if gender == "Male":
            first_name = fake.first_name_male()
            last_name = fake.last_name_male()
        else:
            first_name = fake.first_name_female()
            last_name = fake.last_name_female()

        record = {
            "sales_rep_id": sales_rep_id,
            "rep_code": rep_code,
            "first_name": normalize_name(
                first_name,
                transliterate=NAME_TRANSLITERATION_ENABLED,
            ),
            "last_name": normalize_name(
                last_name,
                transliterate=NAME_TRANSLITERATION_ENABLED,
            ),
            "sales_role": assignment["sales_role"],
            "territory": assignment["territory"],
            "hire_date": generate_hire_date(rng),
            "is_active": SALES_REP_IS_ACTIVE,
        }

        records.append(record)

    return pd.DataFrame(records)

def validate_sales_reps(df: pd.DataFrame) -> None:
    """Validate the sales representatives reference table."""

    validate_configuration()

    expected_columns = [
        "sales_rep_id",
        "rep_code",
        "first_name",
        "last_name",
        "sales_role",
        "territory",
        "hire_date",
        "is_active",
    ]

    if list(df.columns) != expected_columns:
        raise ValueError("Invalid sales representative table columns.")

    if len(df) != N_SALES_REPS:
        raise ValueError(
            f"Expected {N_SALES_REPS} sales reps, found {len(df)}."
        )

    if df.isna().any().any():
        raise ValueError("Sales representative table contains missing values.")

    if not pd.api.types.is_integer_dtype(df["sales_rep_id"]):
        raise ValueError("Sales representative IDs must be integers.")

    if not df["sales_rep_id"].is_unique:
        raise ValueError("Sales representative IDs must be unique.")

    expected_ids = set(range(1, N_SALES_REPS + 1))

    if set(df["sales_rep_id"]) != expected_ids:
        raise ValueError("Invalid sales representative ID values.")

    if not df["rep_code"].is_unique:
        raise ValueError("Sales representative codes must be unique.")

    text_limits = {
        "rep_code": 10,
        "first_name": 50,
        "last_name": 50,
        "sales_role": 30,
        "territory": 100,
    }

    for column, max_length in text_limits.items():
        if not df[column].map(
            lambda value: isinstance(value, str)
        ).all():
            raise ValueError(f"{column} must contain strings.")

        if df[column].str.strip().eq("").any():
            raise ValueError(f"{column} contains empty values.")

        if df[column].str.len().gt(max_length).any():
            raise ValueError(
                f"{column} exceeds the maximum length of {max_length}."
            )

    expected_codes = df["sales_rep_id"].map(
        lambda rep_id: f"SR{rep_id:03d}"
    )

    if not df["rep_code"].eq(expected_codes).all():
        raise ValueError("Sales representative IDs and codes do not match.")

    for column in ("first_name", "last_name"):
        for name in df[column]:
            normalized = normalize_name(
                name,
                transliterate=NAME_TRANSLITERATION_ENABLED,
            )

            if name != normalized:
                raise ValueError(f"Invalid normalized name in {column}.")

    expected_role_counts = {
        SALES_REP_ROLE_AREA: N_AREA_SALES_REPS,
        SALES_REP_ROLE_KAM: N_KEY_ACCOUNT_MANAGERS,
    }

    actual_role_counts = df["sales_role"].value_counts().to_dict()

    if actual_role_counts != expected_role_counts:
        raise ValueError("Invalid sales role distribution.")

    expected_assignments = {
        record["rep_code"]: (
            record["sales_role"],
            record["territory"],
        )
        for record in build_sales_rep_assignments()
    }

    actual_assignments = {
        rep_code: (sales_role, territory)
        for rep_code, sales_role, territory in zip(
            df["rep_code"],
            df["sales_role"],
            df["territory"],
            strict=True,
        )
    }

    if actual_assignments != expected_assignments:
        raise ValueError("Invalid sales representative assignments.")

    if not df["hire_date"].map(
        lambda value: type(value) is date
    ).all():
        raise ValueError("Hiring dates must be date objects.")

    if not df["hire_date"].between(
        SALES_REP_HIRE_DATE_MIN,
        SALES_REP_HIRE_DATE_MAX,
    ).all():
        raise ValueError("Hiring dates are outside the allowed range.")

    if not pd.api.types.is_bool_dtype(df["is_active"]):
        raise ValueError("Active status must be boolean.")

    if not df["is_active"].eq(SALES_REP_IS_ACTIVE).all():
        raise ValueError("All sales representatives must be active.")

def export_sales_reps(
    df: pd.DataFrame,
    output_dir: Path = RAW_DATA_DIR,
) -> Path:
    """Validate and export sales representatives to a CSV file."""

    validate_sales_reps(df)

    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "sales_reps.csv"

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
    )

    return output_path


def main() -> None:
    """Run the sales representatives generation process."""

    sales_reps_df = generate_sales_reps()

    output_path = export_sales_reps(sales_reps_df)

    print("Sales representatives generated successfully.")
    print("Data validation completed successfully.")

    print(sales_reps_df.to_string(index=False))

    print(f"\nTotal sales representatives: {len(sales_reps_df)}")

    print("\nSales role distribution:")
    print(sales_reps_df["sales_role"].value_counts().to_string())

    print(f"\nOutput file: {output_path}")


if __name__ == "__main__":
    main()