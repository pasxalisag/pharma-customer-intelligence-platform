
"""Generate stable customer payment profiles."""

import numpy as np
import pandas as pd

from config.settings import (
    RANDOM_SEED,
    CHANNEL_CONFIG,
    CHANNEL_PAYMENT_METHOD_DISTRIBUTION,
    CHANNEL_PAYMENT_TERMS,
    PAYMENT_METHODS,
    PAYMENT_TERMS_OVERRIDES,
)

from src.data_generation.generate_channels import CHANNEL_IDS


def validate_payment_configuration() -> None:
    """Validate payment configuration."""

    if set(CHANNEL_PAYMENT_METHOD_DISTRIBUTION) != set(CHANNEL_CONFIG):
        raise ValueError("Invalid payment channel configuration.")

    for channel, distribution in CHANNEL_PAYMENT_METHOD_DISTRIBUTION.items():

        if set(distribution) != set(PAYMENT_METHODS):
            raise ValueError(f"Invalid payment methods: {channel}")

        probabilities = np.array(list(distribution.values()))

        if not np.isfinite(probabilities).all():
            raise ValueError(f"Invalid probabilities: {channel}")

        if (probabilities < 0).any():
            raise ValueError(f"Negative probabilities: {channel}")

        if not np.isclose(probabilities.sum(), 1.0):
            raise ValueError(f"Invalid probability sum: {channel}")


def generate_payment_profiles(
    customers: pd.DataFrame,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Assign one stable payment profile per customer."""

    validate_payment_configuration()

    if customers["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer IDs.")

    rng = np.random.default_rng(seed)

    channel_names = {
        value: key
        for key, value in CHANNEL_IDS.items()
    }

    records = []

    for customer in customers.sort_values(
        "customer_id"
    ).itertuples(index=False):

        channel = channel_names[customer.channel_id]

        distribution = CHANNEL_PAYMENT_METHOD_DISTRIBUTION[channel]

        method = str(rng.choice(
            list(distribution.keys()),
            p=list(distribution.values()),
        ))

        terms = PAYMENT_TERMS_OVERRIDES.get(
            method,
            CHANNEL_PAYMENT_TERMS[channel],
        )

        records.append({
            "customer_id": customer.customer_id,
            "payment_method": method,
            "payment_terms_days": terms,
        })

    return pd.DataFrame(
        records,
        columns=[
            "customer_id",
            "payment_method",
            "payment_terms_days",
        ],
    )