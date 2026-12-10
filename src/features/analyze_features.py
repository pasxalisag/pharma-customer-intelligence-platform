import pandas as pd

from config.settings import DATA_DIR


def identify_duplicate_features(features):
    numeric = features.drop(
        columns=["customer_id", "snapshot_date"]
    ).select_dtypes(include="number")

    duplicates = []

    for i, first in enumerate(numeric.columns):
        for second in numeric.columns[i + 1:]:
            if (numeric[first] == numeric[second]).all():
                duplicates.append((first, second))

    return duplicates


if __name__ == "__main__":
    features = pd.read_csv(
        DATA_DIR / "features" / "customer_features.csv"
    )

    duplicates = identify_duplicate_features(features)

    print(f"Duplicate feature pairs: {len(duplicates)}")

    for first, second in duplicates:
        print(f"{first} = {second}")