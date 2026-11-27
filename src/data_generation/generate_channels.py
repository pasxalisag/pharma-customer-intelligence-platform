
"""Generate and validate sales channel reference data."""

from pathlib import Path

import pandas as pd

from config.settings import (
    CHANNEL_CONFIG,
    N_CHANNELS,
    RAW_DATA_DIR,
)


CHANNEL_IDS = {
    "Pharmacies": 1,
    "E-shops": 2,
    "Wholesalers": 3,
    "Retail Chains": 4,
}


def generate_channels() -> pd.DataFrame:
    """Generate the sales channels reference table."""

    if set(CHANNEL_IDS) != set(CHANNEL_CONFIG):
        raise ValueError(
            "Channel identifiers do not match the configuration."
        )

    channels = [
        {
            "channel_id": channel_id,
            "channel_name": channel_name,
        }
        for channel_name, channel_id in CHANNEL_IDS.items()
    ]

    df = pd.DataFrame(channels)

    return df


def validate_channels(df: pd.DataFrame) -> None:
    """Validate the sales channels reference table."""

    expected_columns = [
        "channel_id",
        "channel_name",
    ]

    if list(df.columns) != expected_columns:
        raise ValueError("Invalid channel table columns.")

    if len(df) != N_CHANNELS:
        raise ValueError(
            f"Expected {N_CHANNELS} channels, found {len(df)}."
        )

    if df.isna().any().any():
        raise ValueError("Channel table contains missing values.")

    if not pd.api.types.is_integer_dtype(df["channel_id"]):
        raise ValueError("Channel IDs must be integers.")

    if not df["channel_id"].is_unique:
        raise ValueError("Channel IDs must be unique.")

    if not df["channel_name"].is_unique:
        raise ValueError("Channel names must be unique.")

    actual_mapping = dict(
        zip(df["channel_name"], df["channel_id"])
    )

    if actual_mapping != CHANNEL_IDS:
        raise ValueError("Invalid channel ID or name mapping.")


def export_channels(
    df: pd.DataFrame,
    output_dir: Path = RAW_DATA_DIR,
) -> Path:
    """Validate and export sales channels to a CSV file."""

    validate_channels(df)

    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "channels.csv"

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
    )

    return output_path


def main() -> None:
    """Run the sales channels generation process."""

    channels_df = generate_channels()

    output_path = export_channels(channels_df)

    print("Sales channels generated successfully.")
    print(channels_df.to_string(index=False))
    print(f"Total channels: {len(channels_df)}")
    print(f"Output file: {output_path}")


if __name__ == "__main__":
    main()
