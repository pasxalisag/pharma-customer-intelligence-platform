
"""Generate historical product prices and costs."""

import numpy as np
import pandas as pd

from config.settings import (
    RANDOM_SEED,
    START_DATE,
    END_DATE,
    ANNUAL_COST_CALIBRATION_FACTORS,
    ANNUAL_PRICE_CALIBRATION_FACTORS,
    ANNUAL_PRICE_GROWTH,
    ANNUAL_COST_GROWTH,
    ANNUAL_PRICE_GROWTH_STD,
    ANNUAL_COST_GROWTH_STD,
    MIN_ANNUAL_PRICE_GROWTH,
    MAX_ANNUAL_PRICE_GROWTH,
    MIN_ANNUAL_COST_GROWTH,
    MAX_ANNUAL_COST_GROWTH,
    HISTORICAL_PRICING_ENABLED,
    HISTORICAL_COST_ENABLED,
    PRICE_DECIMAL_PLACES,
    COST_DECIMAL_PLACES,
)


def generate_historical_prices(
    products: pd.DataFrame,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Generate annual product price and cost snapshots."""

    if products["product_id"].duplicated().any():
        raise ValueError("Duplicate product IDs.")

    rng = np.random.default_rng(seed)

    products = products.sort_values(
        "product_id"
    ).reset_index(drop=True)

    prices = products["list_price"].to_numpy(
        dtype=float,
        copy=True,
    )

    costs = products["unit_cost"].to_numpy(
        dtype=float,
        copy=True,
    )

    if (
        not np.isfinite(prices).all()
        or not np.isfinite(costs).all()
        or (prices <= 0).any()
        or (costs < 0).any()
    ):
        raise ValueError("Invalid base prices or costs.")

    snapshots = []

    for year in range(
        START_DATE.year,
        END_DATE.year + 1,
    ):

        if year > START_DATE.year:

            if HISTORICAL_PRICING_ENABLED:

                price_growth = np.clip(
                    rng.normal(
                        ANNUAL_PRICE_GROWTH[year],
                        ANNUAL_PRICE_GROWTH_STD,
                        len(products),
                    ),
                    MIN_ANNUAL_PRICE_GROWTH,
                    MAX_ANNUAL_PRICE_GROWTH,
                )

                prices = np.round(
                    prices * (1 + price_growth),
                    PRICE_DECIMAL_PLACES,
                )

            if HISTORICAL_COST_ENABLED:

                cost_growth = np.clip(
                    rng.normal(
                        ANNUAL_COST_GROWTH[year],
                        ANNUAL_COST_GROWTH_STD,
                        len(products),
                    ),
                    MIN_ANNUAL_COST_GROWTH,
                    MAX_ANNUAL_COST_GROWTH,
                )

                costs = np.round(
                    costs * (1 + cost_growth),
                    COST_DECIMAL_PLACES,
                )

        calibrated_prices = np.round(
            prices * ANNUAL_PRICE_CALIBRATION_FACTORS[year],
            PRICE_DECIMAL_PLACES,
        )

        calibrated_costs = np.round(
            costs * (
                ANNUAL_COST_CALIBRATION_FACTORS[year]
                / ANNUAL_COST_CALIBRATION_FACTORS[START_DATE.year]
            ),
            COST_DECIMAL_PLACES,
        )

        snapshots.append(pd.DataFrame({
            "product_id": products["product_id"],
            "year": year,
            "unit_list_price": calibrated_prices.copy(),
            "unit_cost": calibrated_costs.copy(),
        }))

    return pd.concat(
        snapshots,
        ignore_index=True,
    )