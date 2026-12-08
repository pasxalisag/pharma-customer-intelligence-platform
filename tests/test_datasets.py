"""Validate generated dataset inventory."""

EXPECTED_DATASETS = {
    "channels": (4, 2),
    "sales_reps": (15, 8),
    "products": (200, 9),
    "customers": (1688, 8),
    "orders": (34130, 7),
    "order_items": (984947, 7),
    "active_customers": (1500, 8),
    "annual_summary": (3, 5),
    "churn_history": (188, 4),
    "customer_behavior": (1688, 22),
    "customer_lifecycle": (1688, 4),
}


def test_dataset_inventory(datasets):
    assert set(datasets) == set(EXPECTED_DATASETS)


def test_dataset_shapes(datasets):
    for name, expected_shape in EXPECTED_DATASETS.items():
        assert datasets[name].shape == expected_shape, name
def test_missing_values(datasets):
    for name, df in datasets.items():
        if name == "customer_lifecycle":
            assert df["churn_date"].isna().sum() == 1500
            assert not df.drop(columns="churn_date").isna().any().any()
        else:
            assert not df.isna().any().any(), name


def test_duplicate_records(datasets):
    for name, df in datasets.items():
        assert not df.duplicated().any(), name
def test_primary_keys(datasets):
    primary_keys = {
        "channels": "channel_id",
        "sales_reps": "sales_rep_id",
        "products": "product_id",
        "customers": "customer_id",
        "orders": "order_id",
        "order_items": "order_item_id",
    }

    for table, key in primary_keys.items():
        assert datasets[table][key].is_unique, table
        assert datasets[table][key].notna().all(), table
def test_foreign_keys(datasets):
    relations = [
        ("customers", "channel_id", "channels"),
        ("customers", "sales_rep_id", "sales_reps"),
        ("orders", "customer_id", "customers"),
        ("orders", "sales_rep_id", "sales_reps"),
        ("order_items", "order_id", "orders"),
        ("order_items", "product_id", "products"),
    ]

    for child, key, parent in relations:
        assert datasets[child][key].isin(
            datasets[parent][key]
        ).all(), f"{child}.{key} -> {parent}"
def test_unique_order_products(datasets):
    items = datasets["order_items"]

    assert not items.duplicated(
        subset=["order_id", "product_id"]
    ).any()


def test_order_completeness(datasets):
    assert set(datasets["orders"]["order_id"]) == set(
        datasets["order_items"]["order_id"]
    )
def test_positive_quantities(datasets):
    assert (datasets["order_items"]["quantity"] > 0).all()


def test_valid_prices_and_costs(datasets):
    products = datasets["products"]
    items = datasets["order_items"]

    assert (products["list_price"] > 0).all()
    assert (products["unit_cost"] >= 0).all()
    assert (items["unit_list_price"] > 0).all()
    assert (items["unit_cost"] >= 0).all()


def test_valid_discount_rates(datasets):
    assert datasets["order_items"]["discount_rate"].between(0, 1).all()


def test_valid_payment_terms(datasets):
    assert (datasets["orders"]["payment_terms_days"] >= 0).all()
def test_channel_discount_limits(datasets):
    from config.settings import CHANNEL_CONFIG

    items = datasets["order_items"].merge(
        datasets["orders"][["order_id", "customer_id"]],
        on="order_id"
    ).merge(
        datasets["customers"][["customer_id", "channel_id"]],
        on="customer_id"
    ).merge(
        datasets["channels"],
        on="channel_id"
    )

    for channel, config in CHANNEL_CONFIG.items():
        discounts = items.loc[
            items["channel_name"] == channel, "discount_rate"
        ]

        assert not discounts.empty
        assert discounts.between(
            config["min_discount"],
            config["max_discount"]
        ).all(), channel
def test_payment_terms_by_channel(datasets):
    from config.settings import CHANNEL_PAYMENT_TERMS

    orders = datasets["orders"].merge(
        datasets["customers"][["customer_id", "channel_id"]],
        on="customer_id"
    ).merge(
        datasets["channels"],
        on="channel_id"
    )

    expected = orders["channel_name"].map(CHANNEL_PAYMENT_TERMS)

    expected = expected.mask(
        orders["payment_method"] == "Cash on Delivery", 0
    )

    assert (orders["payment_terms_days"] == expected).all()


def test_valid_payment_methods(datasets):
    from config.settings import PAYMENT_METHODS

    assert datasets["orders"]["payment_method"].isin(
        PAYMENT_METHODS
    ).all()


def test_valid_order_statuses(datasets):
    from config.settings import ORDER_STATUS_DISTRIBUTION

    assert datasets["orders"]["order_status"].isin(
        ORDER_STATUS_DISTRIBUTION.keys()
    ).all()
def test_order_status_distribution(datasets):
    from config.settings import ORDER_STATUS_DISTRIBUTION

    actual = datasets["orders"]["order_status"].value_counts(
        normalize=True
    )

    for status, expected in ORDER_STATUS_DISTRIBUTION.items():
        assert abs(actual.get(status, 0) - expected) <= 0.001, status
def test_order_date_range(datasets):
    import pandas as pd
    from config.settings import START_DATE, END_DATE

    dates = pd.to_datetime(datasets["orders"]["order_date"])

    assert dates.between(
        pd.Timestamp(START_DATE),
        pd.Timestamp(END_DATE)
    ).all()
def test_order_dates_within_customer_lifecycle(datasets):
    import pandas as pd

    orders = datasets["orders"].merge(
        datasets["customer_lifecycle"],
        on="customer_id",
        validate="many_to_one"
    )

    order_dates = pd.to_datetime(orders["order_date"])
    acquisition_dates = pd.to_datetime(orders["acquisition_date"])
    churn_dates = pd.to_datetime(orders["churn_date"])

    assert (order_dates >= acquisition_dates).all()

    assert (
        churn_dates.isna() | (order_dates < churn_dates)
    ).all()


def test_customer_lifecycle_dates(datasets):
    import pandas as pd

    lifecycle = datasets["customer_lifecycle"]

    acquisition = pd.to_datetime(lifecycle["acquisition_date"])
    churn = pd.to_datetime(lifecycle["churn_date"])

    assert (churn.isna() | (churn > acquisition)).all()
def test_annual_customer_targets(datasets):
    import pandas as pd
    from config.settings import ACTIVE_CUSTOMER_TARGETS

    lifecycle = datasets["customer_lifecycle"]

    acquisition = pd.to_datetime(lifecycle["acquisition_date"])
    churn = pd.to_datetime(lifecycle["churn_date"])

    for year, target in ACTIVE_CUSTOMER_TARGETS.items():
        cutoff = pd.Timestamp(f"{year}-12-31")

        active = (
            (acquisition <= cutoff)
            & (churn.isna() | (churn > cutoff))
        )

        assert active.sum() == target, year
def test_annual_channel_customer_targets(datasets):
    import pandas as pd
    from config.settings import CHANNEL_CUSTOMER_TARGETS

    lifecycle = datasets["customer_lifecycle"].merge(
        datasets["customers"][["customer_id", "channel_id"]],
        on="customer_id"
    ).merge(
        datasets["channels"],
        on="channel_id"
    )

    acquisition = pd.to_datetime(lifecycle["acquisition_date"])
    churn = pd.to_datetime(lifecycle["churn_date"])

    for year, targets in CHANNEL_CUSTOMER_TARGETS.items():
        cutoff = pd.Timestamp(f"{year}-12-31")

        active = lifecycle[
            (acquisition <= cutoff)
            & (churn.isna() | (churn > cutoff))
        ]

        actual = active["channel_name"].value_counts()

        for channel, target in targets.items():
            assert actual.get(channel, 0) == target, (year, channel)
def test_geographic_targets(datasets):
    from config.geographic_catalog import REGION_CHANNEL_TARGETS_2025

    customers = datasets["active_customers"]

    for region, targets in REGION_CHANNEL_TARGETS_2025.items():
        for channel_id, target in enumerate(targets, start=1):
            actual = (
                (customers["region"] == region)
                & (customers["channel_id"] == channel_id)
            ).sum()

            assert actual == target, (region, channel_id)
def test_annual_revenue_targets(datasets):
    from config.settings import ANNUAL_REVENUE_TARGETS
    from src.data_generation.calibrate_revenue import evaluate_revenue

    for year in ANNUAL_REVENUE_TARGETS:
        result = evaluate_revenue(
            datasets["orders"],
            datasets["order_items"],
            year
        )

        assert result["passed"], result
def test_annual_gross_margin(datasets):
    from config.settings import (
        TARGET_GROSS_MARGIN,
        GROSS_MARGIN_TOLERANCE
    )
    from src.data_generation.calibrate_margin import evaluate_annual_margin

    results = evaluate_annual_margin(
        datasets["orders"],
        datasets["order_items"]
    )

    deviations = (
        results["margin_pct"] / 100 - TARGET_GROSS_MARGIN
    ).abs()

    assert (deviations <= GROSS_MARGIN_TOLERANCE).all()
def test_pending_order_dates(datasets):
    import pandas as pd
    from config.settings import END_DATE, ORDER_PENDING_WINDOW_DAYS

    orders = datasets["orders"]

    pending = orders.loc[
        orders["order_status"] == "Pending", "order_date"
    ]

    days = (
        pd.Timestamp(END_DATE) - pd.to_datetime(pending)
    ).dt.days

    assert not pending.empty
    assert (days >= 0).all()
    assert (days < ORDER_PENDING_WINDOW_DAYS).all()
def test_order_sales_rep_consistency(datasets):
    orders = datasets["orders"].merge(
        datasets["customers"][["customer_id", "sales_rep_id"]],
        on="customer_id",
        suffixes=("_order", "_customer"),
        validate="many_to_one"
    )

    assert (
        orders["sales_rep_id_order"]
        == orders["sales_rep_id_customer"]
    ).all()
def test_active_customer_consistency(datasets):
    lifecycle = datasets["customer_lifecycle"]

    expected = set(
        lifecycle.loc[
            lifecycle["churn_date"].isna(), "customer_id"
        ]
    )

    actual = set(datasets["active_customers"]["customer_id"])

    assert actual == expected


def test_churn_history_consistency(datasets):
    lifecycle = datasets["customer_lifecycle"]

    expected = set(
        lifecycle.loc[
            lifecycle["churn_date"].notna(), "customer_id"
        ]
    )

    actual = set(datasets["churn_history"]["customer_id"])

    assert actual == expected
def test_customer_behavior_integrity(datasets):
    behavior = datasets["customer_behavior"]
    customers = datasets["customers"]

    assert behavior["customer_id"].is_unique

    assert set(behavior["customer_id"]) == set(
        customers["customer_id"]
    )
def test_customer_behavior_parameters(datasets):
    from src.data_generation.generate_customer_behavior import (
        validate_customer_behavior
    )

    validate_customer_behavior(
        datasets["customer_behavior"],
        datasets["customers"]
    )
def test_historical_prices(datasets):
    import pandas as pd
    import numpy as np
    from config.settings import RANDOM_SEED
    from src.data_generation.generate_historical_prices import (
        generate_historical_prices
    )

    pricing_seed = int(
        np.random.SeedSequence(RANDOM_SEED)
        .spawn(6)[5]
        .generate_state(1)[0]
    )

    expected = generate_historical_prices(
        datasets["products"],
        seed=pricing_seed
    )

    items = datasets["order_items"].merge(
        datasets["orders"][["order_id", "order_date"]],
        on="order_id"
    )

    items["year"] = pd.to_datetime(items["order_date"]).dt.year

    checked = items.merge(
        expected[["product_id", "year", "unit_list_price"]],
        on=["product_id", "year"],
        how="left",
        suffixes=("_actual", "_expected"),
        validate="many_to_one"
    )

    assert (
        checked["unit_list_price_actual"]
        == checked["unit_list_price_expected"]
    ).all()
def test_historical_costs(datasets):
    import pandas as pd
    import numpy as np
    from config.settings import RANDOM_SEED
    from src.data_generation.generate_historical_prices import (
        generate_historical_prices
    )

    pricing_seed = int(
        np.random.SeedSequence(RANDOM_SEED)
        .spawn(6)[5]
        .generate_state(1)[0]
    )

    expected = generate_historical_prices(
        datasets["products"],
        seed=pricing_seed
    )

    items = datasets["order_items"].merge(
        datasets["orders"][["order_id", "order_date"]],
        on="order_id"
    )

    items["year"] = pd.to_datetime(items["order_date"]).dt.year

    checked = items.merge(
        expected[["product_id", "year", "unit_cost"]],
        on=["product_id", "year"],
        how="left",
        suffixes=("_actual", "_expected"),
        validate="many_to_one"
    )

    assert (
        checked["unit_cost_actual"]
        == checked["unit_cost_expected"]
    ).all()
def test_product_popularity(datasets):
    orders = datasets["orders"]
    completed = orders.loc[
        orders["order_status"] == "Completed", "order_id"
    ]

    items = datasets["order_items"]
    items = items[items["order_id"].isin(completed)].copy()

    items["revenue"] = (
        items["quantity"]
        * items["unit_list_price"]
        * (1 - items["discount_rate"])
    )

    revenue = items.groupby("product_id")["revenue"].sum()
    revenue = revenue.sort_values(ascending=False)
    shares = revenue / revenue.sum()

    assert len(shares) == 200
    assert abs(shares.iloc[:40].sum() - 0.65) <= 0.02
    assert abs(shares.iloc[40:100].sum() - 0.25) <= 0.02
    assert abs(shares.iloc[100:].sum() - 0.10) <= 0.02
def test_annual_summary(datasets):
    import pandas as pd

    summary = datasets["annual_summary"]
    lifecycle = datasets["customer_lifecycle"]

    acquisition = pd.to_datetime(lifecycle["acquisition_date"])
    churn = pd.to_datetime(lifecycle["churn_date"])

    for row in summary.itertuples(index=False):
        assert row.acquired_customers == (
            acquisition.dt.year == row.year
        ).sum()

        assert row.churned_customers == (
            churn.dt.year == row.year
        ).sum()

        assert row.closing_customers == (
            row.opening_customers
            + row.acquired_customers
            - row.churned_customers
        )