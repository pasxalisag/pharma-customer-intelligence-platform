import pandas as pd

from src.features.sales_data import load_sales_data


def filter_sales_window(sales, snapshot_date, window_days):
    snapshot_date = pd.Timestamp(snapshot_date)

    start_date = snapshot_date - pd.Timedelta(
        days=window_days
    )

    return sales.loc[
        (sales["order_date"] > start_date)
        & (sales["order_date"] <= snapshot_date)
    ]

def validate_sales_window(window, snapshot_date, window_days):
    snapshot_date = pd.Timestamp(snapshot_date)
    start_date = snapshot_date - pd.Timedelta(days=window_days)

    assert (window["order_date"] > start_date).all()
    assert (window["order_date"] <= snapshot_date).all()

    print(f"{window_days}-day window validation passed.")

if __name__ == "__main__":
    sales = load_sales_data()

    for days in (90, 180, 365):
        window = filter_sales_window(
            sales, "2024-12-31", days
        )

        print(f"{days} days: {len(window):,} records")
        print(window["order_date"].min())
        print(window["order_date"].max())
        validate_sales_window(
            window, "2024-12-31", days
        )