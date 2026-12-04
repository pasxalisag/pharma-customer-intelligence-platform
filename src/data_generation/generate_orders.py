
"""Generate synthetic customer orders."""

import numpy as np
import pandas as pd
from pathlib import Path

from config.settings import (
    RANDOM_SEED,
    START_DATE,
    END_DATE,
    RAW_DATA_DIR,
    ANNUAL_ORDER_FREQUENCY_FACTORS,
    ORDER_STATUS_DISTRIBUTION,
    ORDER_PENDING_WINDOW_DAYS,
    CHANNEL_PAYMENT_TERMS,
    CHANNEL_PAYMENT_METHOD_DISTRIBUTION,
    PAYMENT_TERMS_OVERRIDES,
    ORDER_ALLOW_SAME_DAY,
)

from src.data_generation.generate_channels import CHANNEL_IDS

from src.data_generation.generate_order_frequency import (
    calculate_customer_exposure,
    generate_order_count,
)

from src.data_generation.generate_order_dates import (
    generate_order_dates,
)

from src.data_generation.generate_order_status import (
    generate_order_statuses,
)

from src.data_generation.generate_payment_profiles import (
    generate_payment_profiles,
)


ORDER_COLUMNS = [
    "order_id",
    "customer_id",
    "sales_rep_id",
    "order_date",
    "order_status",
    "payment_method",
    "payment_terms_days",
]


def generate_orders(
    customers: pd.DataFrame,
    customer_behavior: pd.DataFrame,
    customer_lifecycle: pd.DataFrame,
    seed: int = RANDOM_SEED,
    frequency_factors: dict | None = None,
) -> pd.DataFrame:
    """Generate orders across the simulation period."""

    if frequency_factors is None:
        frequency_factors = ANNUAL_ORDER_FREQUENCY_FACTORS

    seeds = np.random.SeedSequence(seed).spawn(4)

    frequency_rngs = {
        year: np.random.default_rng(
            np.random.SeedSequence([seed, year, 0])
        )
        for year in range(START_DATE.year, END_DATE.year + 1)
    }
    dates_rngs = {
        year: np.random.default_rng(
            np.random.SeedSequence([seed, year, 1])
        )
        for year in range(START_DATE.year, END_DATE.year + 1)
    }
    status_rng = np.random.default_rng(seeds[2])
    payment_seed = int(seeds[3].generate_state(1)[0])

    channel_names = {
        value: key
        for key, value in CHANNEL_IDS.items()
    }

    payment_profiles = generate_payment_profiles(
        customers,
        seed=payment_seed,
    )

    for dataset in (
        customers,
        customer_behavior,
        customer_lifecycle,
    ):
        if dataset["customer_id"].duplicated().any():
            raise ValueError("Duplicate customer IDs.")

        if set(dataset["customer_id"]) != set(customers["customer_id"]):
            raise ValueError("Inconsistent customer IDs.")

    population = customers[
        ["customer_id", "channel_id", "sales_rep_id"]
    ].merge(
        customer_behavior[
            [
                "customer_id",
                "order_frequency_factor",
                "seasonality_sensitivity",
            ]
        ],
        on="customer_id",
        validate="one_to_one",
    ).merge(
        customer_lifecycle[
            ["customer_id", "acquisition_date", "churn_date"]
        ],
        on="customer_id",
        validate="one_to_one",
    ).merge(
        payment_profiles,
        on="customer_id",
        validate="one_to_one",
    )

    population = population.sort_values("customer_id")

    records = []

    for customer in population.itertuples(index=False):

        channel = channel_names[customer.channel_id]

        acquisition_date = pd.Timestamp(
            customer.acquisition_date
        ).date()

        churn_date = (
            None
            if pd.isna(customer.churn_date)
            else pd.Timestamp(customer.churn_date).date()
        )

        for year in range(
            START_DATE.year,
            END_DATE.year + 1,
        ):

            exposure = calculate_customer_exposure(
                acquisition_date,
                churn_date,
                year,
            )

            order_count = generate_order_count(
                channel,
                customer.order_frequency_factor
                * frequency_factors[year],
                exposure,
                frequency_rngs[year],
            )

            dates = generate_order_dates(
                acquisition_date,
                churn_date,
                year,
                order_count,
                customer.seasonality_sensitivity,
                dates_rngs[year],
            )

            for order_date in dates:

                records.append({
                    "customer_id": customer.customer_id,
                    "sales_rep_id": customer.sales_rep_id,
                    "order_date": order_date,
                    "payment_method": customer.payment_method,
                    "payment_terms_days": customer.payment_terms_days,
                })

    orders = pd.DataFrame(
        records,
        columns=[
            "customer_id",
            "sales_rep_id",
            "order_date",
            "payment_method",
            "payment_terms_days",
        ],
    )

    orders = orders.sort_values(
        ["order_date", "customer_id"],
        kind="stable",
    ).reset_index(drop=True)

    orders["order_status"] = generate_order_statuses(
        orders["order_date"].tolist(),
        status_rng,
        seed=seed,
    )

    orders.insert(
        0,
        "order_id",
        range(1, len(orders) + 1),
    )

    return orders[ORDER_COLUMNS]

def validate_orders(
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    customer_lifecycle: pd.DataFrame,
) -> None:
    """Validate order integrity and business rules."""

    if list(orders.columns) != ORDER_COLUMNS:
        raise ValueError("Invalid order schema.")

    if orders.empty:
        raise ValueError("Empty orders dataset.")

    if orders.isna().any().any():
        raise ValueError("Missing order values.")

    if orders["order_id"].tolist() != list(
        range(1, len(orders) + 1)
    ):
        raise ValueError("Invalid order IDs.")

    if not orders["customer_id"].isin(
        customers["customer_id"]
    ).all():
        raise ValueError("Invalid customer references.")

    if not orders["order_status"].isin(
        ORDER_STATUS_DISTRIBUTION
    ).all():
        raise ValueError("Invalid order statuses.")

    data = orders.merge(
        customers[
            ["customer_id", "channel_id", "sales_rep_id"]
        ],
        on="customer_id",
        suffixes=("", "_customer"),
        validate="many_to_one",
    ).merge(
        customer_lifecycle[
            ["customer_id", "acquisition_date", "churn_date"]
        ],
        on="customer_id",
        validate="many_to_one",
    )

    if len(data) != len(orders):
        raise ValueError("Missing customer lifecycle records.")

    if not data["sales_rep_id"].eq(
        data["sales_rep_id_customer"]
    ).all():
        raise ValueError("Invalid sales representative assignment.")

    dates = pd.to_datetime(data["order_date"])
    acquisitions = pd.to_datetime(data["acquisition_date"])
    churn = pd.to_datetime(data["churn_date"])

    if not dates.between(
        pd.Timestamp(START_DATE),
        pd.Timestamp(END_DATE),
    ).all():
        raise ValueError("Orders outside simulation period.")

    if not dates.is_monotonic_increasing:
        raise ValueError("Orders are not chronological.")

    if acquisitions.isna().any():
        raise ValueError("Missing acquisition dates.")

    if (dates < acquisitions).any():
        raise ValueError("Orders before customer acquisition.")

    if (churn.notna() & (dates >= churn)).any():
        raise ValueError("Orders on or after customer churn.")

    if not ORDER_ALLOW_SAME_DAY:
        if data.duplicated(
            ["customer_id", "order_date"]
        ).any():
            raise ValueError("Duplicate daily customer orders.")

        total = len(orders)

        expected_pending = int(
            total * ORDER_STATUS_DISTRIBUTION["Pending"] + 0.5
        )

        expected_cancelled = sum(
            int(count * ORDER_STATUS_DISTRIBUTION["Cancelled"] + 0.5)
            for count in dates.dt.year.value_counts()
        )

        expected_counts = {
            "Pending": expected_pending,
            "Cancelled": expected_cancelled,
            "Completed": total - expected_pending - expected_cancelled,
        }

        for status, expected in expected_counts.items():
            actual = orders["order_status"].eq(status).sum()

            if actual != expected:
                raise ValueError(f"Invalid status count: {status}")

    pending = dates[data["order_status"].eq("Pending")]

    if not (
        (pd.Timestamp(END_DATE) - pending).dt.days
        < ORDER_PENDING_WINDOW_DAYS
    ).all():
        raise ValueError("Invalid pending order dates.")

    channel_names = {
        value: key
        for key, value in CHANNEL_IDS.items()
    }

    for channel_id, channel in channel_names.items():

        subset = data[data["channel_id"].eq(channel_id)]

        allowed_methods = [
            method
            for method, probability in
            CHANNEL_PAYMENT_METHOD_DISTRIBUTION[channel].items()
            if probability > 0
        ]

        if not subset["payment_method"].isin(
            allowed_methods
        ).all():
            raise ValueError(f"Invalid payment method: {channel}")

        expected_terms = subset["payment_method"].map(
            lambda method: PAYMENT_TERMS_OVERRIDES.get(
                method,
                CHANNEL_PAYMENT_TERMS[channel],
            )
        )

        if not subset["payment_terms_days"].eq(
            expected_terms
        ).all():
            raise ValueError(f"Invalid payment terms: {channel}")

    payment_consistency = orders.groupby("customer_id")[
        ["payment_method", "payment_terms_days"]
    ].nunique()

    if (payment_consistency > 1).any().any():
        raise ValueError("Inconsistent customer payment profiles.")

def export_orders(
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    customer_lifecycle: pd.DataFrame,
    output_dir: Path = RAW_DATA_DIR,
) -> Path:
    """Validate and export orders to CSV."""

    validate_orders(
        orders,
        customers,
        customer_lifecycle,
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "orders.csv"

    orders.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
    )

    return output_path

def main() -> None:
    """Generate and inspect the orders dataset."""

    customers = pd.read_csv(
        RAW_DATA_DIR / "customers.csv"
    )

    behavior = pd.read_csv(
        RAW_DATA_DIR / "customer_behavior.csv"
    )

    lifecycle = pd.read_csv(
        RAW_DATA_DIR / "customer_lifecycle.csv"
    )

    orders = generate_orders(
        customers,
        behavior,
        lifecycle,
    )

    print("Dataset shape:", orders.shape)

    print("\nSample:")
    print(orders.head())

    print("\nAnnual orders:")
    print(
        pd.to_datetime(orders["order_date"])
        .dt.year.value_counts()
        .sort_index()
    )

    print("\nOrder statuses:")
    print(orders["order_status"].value_counts())

    print("\nPayment methods:")
    print(orders["payment_method"].value_counts())

    output_path = export_orders(
        orders,
        customers,
        lifecycle,
    )

    print("\nValidation: PASSED")
    print("Exported:", output_path)

if __name__ == "__main__":
    main()