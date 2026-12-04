"""Automated annual revenue calibration."""

import pandas as pd

from src.data_generation.generate_orders import generate_orders
from src.data_generation.generate_order_items import generate_order_items

from config.settings import (
    ANNUAL_REVENUE_TARGETS,
    REVENUE_CALIBRATION_MIN_FACTOR,
    REVENUE_CALIBRATION_MAX_FACTOR,
    REVENUE_CALIBRATION_MAX_ITERATIONS,
    REVENUE_CALIBRATION_FACTOR_DECIMALS,
    REVENUE_CALIBRATION_TOLERANCE,
)


def evaluate_revenue(
    orders: pd.DataFrame,
    order_items: pd.DataFrame,
    year: int,
) -> dict:

    annual_orders = orders.loc[
        (pd.to_datetime(orders["order_date"]).dt.year == year)
        & (orders["order_status"] == "Completed"),
        ["order_id"],
    ]

    data = order_items.merge(
        annual_orders,
        on="order_id",
        validate="many_to_one",
    )

    revenue = float((
        data["quantity"]
        * data["unit_list_price"]
        * (1 - data["discount_rate"])
    ).sum())

    target = ANNUAL_REVENUE_TARGETS[year]

    deviation = revenue / target - 1

    return {
        "year": year,
        "revenue": revenue,
        "target": target,
        "deviation_pct": deviation * 100,
        "passed": abs(deviation) <= REVENUE_CALIBRATION_TOLERANCE,
    }

def evaluate_simulation(
    customers,
    customer_behavior,
    customer_lifecycle,
    products,
    frequency_factors,
    year,
):
    orders = generate_orders(
        customers,
        customer_behavior,
        customer_lifecycle,
        frequency_factors=frequency_factors,
    )

    order_items = generate_order_items(
        orders,
        customers,
        products,
        customer_behavior,
    )

    return evaluate_revenue(
        orders,
        order_items,
        year,
    )

def suggest_next_factor(factor, revenue, target):

    if revenue <= 0:
        raise ValueError("Invalid revenue.")

    suggested = factor * target / revenue

    suggested = max(
        REVENUE_CALIBRATION_MIN_FACTOR,
        min(REVENUE_CALIBRATION_MAX_FACTOR, suggested),
    )

    return round(
        suggested,
        REVENUE_CALIBRATION_FACTOR_DECIMALS,
    )

def calibrate_year(
    customers,
    customer_behavior,
    customer_lifecycle,
    products,
    frequency_factors,
    year,
):
    factors = frequency_factors.copy()
    tested = set()
    best = None

    for iteration in range(REVENUE_CALIBRATION_MAX_ITERATIONS):

        factor = factors[year]
        tested.add(factor)

        result = evaluate_simulation(
            customers,
            customer_behavior,
            customer_lifecycle,
            products,
            factors,
            year,
        )

        result["factor"] = factor

        print(
            f"{year} | Iteration {iteration + 1} | "
            f"Factor: {factor:.4f} | "
            f"Deviation: {result['deviation_pct']:.4f}%",
            flush=True,
        )

        if best is None or abs(result["deviation_pct"]) < abs(best["deviation_pct"]):
            best = result

        if result["passed"]:
            return result

        next_factor = suggest_next_factor(
            factor,
            result["revenue"],
            result["target"],
        )

        if next_factor in tested:
            candidates = [
                round(best["factor"] + offset * 0.0025, 4)
                for offset in range(-20, 21)
            ]

            candidates = [
                f for f in candidates
                if f not in tested
                and REVENUE_CALIBRATION_MIN_FACTOR
                <= f <= REVENUE_CALIBRATION_MAX_FACTOR
            ]

            if not candidates:
                break

            next_factor = min(
                candidates,
                key=lambda f: abs(f - best["factor"]),
            )

        factors[year] = next_factor

    return best

def calibrate_all_years(
    customers,
    customer_behavior,
    customer_lifecycle,
    products,
    frequency_factors,
):
    factors = frequency_factors.copy()
    results = []

    for year in sorted(ANNUAL_REVENUE_TARGETS):

        result = calibrate_year(
            customers,
            customer_behavior,
            customer_lifecycle,
            products,
            factors,
            year,
        )

        factors[year] = result["factor"]
        results.append(result)

        if not result["passed"]:
            break

    return factors, pd.DataFrame(results)

def main():
    from config.settings import ANNUAL_ORDER_FREQUENCY_FACTORS

    customers = pd.read_csv("data/raw/customers.csv")
    behavior = pd.read_csv("data/raw/customer_behavior.csv")
    lifecycle = pd.read_csv("data/raw/customer_lifecycle.csv")
    products = pd.read_csv("data/raw/products.csv")

    factors, results = calibrate_all_years(
        customers,
        behavior,
        lifecycle,
        products,
        ANNUAL_ORDER_FREQUENCY_FACTORS,
    )

    print("\nCalibration results:")
    print(results.round(4).to_string(index=False))

    print("\nRecommended factors:")
    print(factors)

    success = (
        len(results) == len(ANNUAL_REVENUE_TARGETS)
        and results["passed"].all()
    )

    print("\nCalibration:", "PASSED" if success else "FAILED")


if __name__ == "__main__":
    main()