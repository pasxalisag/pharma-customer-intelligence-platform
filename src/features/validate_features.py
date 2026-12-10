import numpy as np
import pandas as pd

from config.settings import DATA_DIR, FEATURE_WINDOWS


def validate_cross_features(features):
    for days in FEATURE_WINDOWS:
        assert np.allclose(
            features[f"monetary_{days}d"],
            features[f"total_cogs_{days}d"]
            + features[f"gross_profit_{days}d"],
        )

        assert np.allclose(
            features[f"monetary_{days}d"],
            features[f"frequency_{days}d"]
            * features[f"average_order_value_{days}d"],
        )

    for metric, recent, change in (
        ("revenue", "monetary_90d", "revenue_change_90d"),
        ("orders", "frequency_90d", "order_change_90d"),
        ("units", "total_units_90d", "unit_change_90d"),
    ):
        assert np.allclose(
            features[change],
            features[recent] - features[f"previous_{metric}"],
        )

    print("Cross-feature validation passed.")


if __name__ == "__main__":
    features = pd.read_csv(
        DATA_DIR / "features" / "customer_features.csv"
    )

    validate_cross_features(features)