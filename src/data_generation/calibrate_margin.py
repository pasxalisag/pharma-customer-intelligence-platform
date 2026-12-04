"""Gross margin calibration."""

import pandas as pd

from config.settings import TARGET_GROSS_MARGIN


def calculate_cost_factor(revenue, cogs):
    if revenue <= 0 or cogs <= 0:
        raise ValueError("Invalid financial values.")

    target_cogs = revenue * (1 - TARGET_GROSS_MARGIN)

    return target_cogs / cogs

def evaluate_annual_margin(orders, order_items):
    completed = orders.loc[
        orders["order_status"] == "Completed",
        ["order_id", "order_date"]
    ]

    data = order_items.merge(
        completed, on="order_id", validate="many_to_one"
    )

    data["year"] = pd.to_datetime(data["order_date"]).dt.year

    data["revenue"] = (
        data["quantity"]
        * data["unit_list_price"]
        * (1 - data["discount_rate"])
    )

    data["cogs"] = data["quantity"] * data["unit_cost"]

    result = data.groupby("year")[["revenue", "cogs"]].sum()

    result["margin_pct"] = (
        100 * (1 - result["cogs"] / result["revenue"])
    )

    result["cost_factor"] = result.apply(
        lambda row: calculate_cost_factor(
            row["revenue"], row["cogs"]
        ),
        axis=1,
    )

    return result