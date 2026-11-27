
"""Generate synthetic customer business names."""

from faker import Faker
from random import Random
from unidecode import unidecode

from config.settings import (
    CUSTOMER_NAME_TRANSLITERATION_ENABLED,
)


BUSINESS_PREFIXES = [
    "Hellenic", "Aegean", "Mediterranean",
    "Olympus", "Helios", "Gaia", "Athena",
    "Prime", "Pure", "Natural", "Vital",
    "Essential", "Optimum", "Harmony",
    "Balance", "Alpha", "Omega",
]

CHANNEL_SUFFIXES = {
    "E-shops": [
        "Health Store", "Wellness Online",
        "Pharma Direct", "Nutrition Shop",
        "Vita Store", "Health Market",
        "Supplements Online", "Wellness Hub",
    ],
    "Wholesalers": [
        "Pharma Distribution", "Health Supplies",
        "Medical Trading", "Pharma Logistics",
        "Healthcare Wholesale",
    ],
    "Retail Chains": [
        "Health Centers", "Wellness Stores",
        "Pharmacy Group", "Nutrition Centers",
        "Health Retail",
    ],
}


def generate_customer_name(
    channel: str,
    fake: Faker,
    rng: Random,
    used_names: set[str],
) -> str:
    """Generate a unique synthetic business name."""

    for _ in range(1000):

        if channel == "Pharmacies":
            name = (
                f"{fake.last_name()} "
                f"{fake.first_name()} Pharmacy"
            )

        elif channel in CHANNEL_SUFFIXES:
            prefix = rng.choice(BUSINESS_PREFIXES)
            suffix = rng.choice(CHANNEL_SUFFIXES[channel])

            name = f"{prefix} {suffix}"
            if rng.random() < 0.5:
                name = f"{name} {fake.last_name()}"

        else:
            raise ValueError(f"Unknown channel: {channel}")

        if CUSTOMER_NAME_TRANSLITERATION_ENABLED:
            name = unidecode(name)

        name = " ".join(name.split())

        if name.casefold() not in used_names:
            used_names.add(name.casefold())
            return name

    raise ValueError(
        f"Unable to generate unique name for {channel}."
    )
