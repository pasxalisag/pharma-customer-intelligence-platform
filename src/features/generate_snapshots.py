import pandas as pd

from config.settings import (
    SNAPSHOT_START_DATE,
    SNAPSHOT_END_DATE,
    SNAPSHOT_FREQUENCY,
)


def generate_snapshot_dates():
    return pd.date_range(
        start=SNAPSHOT_START_DATE,
        end=SNAPSHOT_END_DATE,
        freq=SNAPSHOT_FREQUENCY,
    ).date.tolist()


if __name__ == "__main__":
    snapshots = generate_snapshot_dates()

    print(f"Total snapshots: {len(snapshots)}")
    print(f"First snapshot: {snapshots[0]}")
    print(f"Last snapshot: {snapshots[-1]}")