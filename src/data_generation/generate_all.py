"""Master pipeline for synthetic data generation."""

from time import perf_counter

from config.settings import (
    RANDOM_SEED,
    RAW_DATA_DIR,
    ANNUAL_REVENUE_TARGETS,
    TARGET_GROSS_MARGIN,
    GROSS_MARGIN_TOLERANCE,
)

from src.data_generation.generate_channels import (
    generate_channels,
    export_channels,
)

from src.data_generation.generate_sales_reps import (
    generate_sales_reps,
    export_sales_reps,
)

from src.data_generation.generate_products import (
    generate_products,
    export_products,
)

from src.data_generation.simulate_customer_lifecycle import (
    simulate_customer_lifecycle,
    export_customer_lifecycle,
)

from src.data_generation.generate_orders import generate_orders
from src.data_generation.generate_order_items import generate_order_items

from src.data_generation.generate_orders import (
    validate_orders,
    export_orders,
)

from src.data_generation.generate_order_items import (
    validate_order_items,
    export_order_items,
)

from src.data_generation.calibrate_revenue import evaluate_revenue
from src.data_generation.calibrate_margin import evaluate_annual_margin

from src.data_generation.generate_channels import validate_channels
from src.data_generation.generate_sales_reps import validate_sales_reps
from src.data_generation.generate_products import validate_products
from src.data_generation.simulate_customer_lifecycle import validate_customer_lifecycle

def generate_all(seed: int = RANDOM_SEED):
    start_time = perf_counter()

    print("Generating channels...")
    channels = generate_channels()

    print("Generating sales representatives...")
    sales_reps = generate_sales_reps(seed=seed)

    print("Generating products...")
    products = generate_products(seed=seed)

    print("Generating customer lifecycle...")
    lifecycle_results = simulate_customer_lifecycle(seed=seed)

    customers = lifecycle_results["customers"]
    behavior = lifecycle_results["customer_behavior"]
    lifecycle = lifecycle_results["customer_lifecycle"]

    print("Generating orders...")
    orders = generate_orders(
        customers,
        behavior,
        lifecycle,
        seed=seed,
    )

    print("Generating order items...")
    order_items = generate_order_items(
        orders,
        customers,
        products,
        behavior,
        seed=seed,
    )

    print("Validating orders...")
    validate_orders(
        orders,
        customers,
        lifecycle,
    )

    print("Validating order items...")
    validate_order_items(
        order_items,
        orders,
        customers,
        products,
        seed=seed,
    )

    print("Transactional validation: PASSED")

    print("Validating master data...")

    validate_channels(channels)
    validate_sales_reps(sales_reps)
    validate_products(products)
    validate_customer_lifecycle(lifecycle_results)

    print("Master data validation: PASSED")

    print("Validating annual revenue...")

    for year in sorted(ANNUAL_REVENUE_TARGETS):
        result = evaluate_revenue(orders, order_items, year)

        if not result["passed"]:
            raise ValueError(f"Revenue validation failed: {year}")

    print("Revenue validation: PASSED")

    print("Validating gross margin...")

    margins = evaluate_annual_margin(orders, order_items)

    deviations = (
        margins["margin_pct"] / 100 - TARGET_GROSS_MARGIN
    ).abs()

    if not deviations.le(GROSS_MARGIN_TOLERANCE).all():
        raise ValueError("Gross margin validation failed.")

    print("Gross margin validation: PASSED")

    print("Exporting datasets...")

    export_channels(channels, output_dir=RAW_DATA_DIR)
    export_sales_reps(sales_reps, output_dir=RAW_DATA_DIR)
    export_products(products, output_dir=RAW_DATA_DIR)

    export_customer_lifecycle(
        lifecycle_results,
        output_dir=RAW_DATA_DIR,
    )

    export_orders(
        orders,
        customers,
        lifecycle,
        output_dir=RAW_DATA_DIR,
    )

    export_order_items(
        order_items,
        orders,
        customers,
        products,
        output_dir=RAW_DATA_DIR,
        seed=seed,
    )

    print("Dataset export: COMPLETED")

    elapsed = perf_counter() - start_time

    print("\n--- Generation Summary ---")
    print(f"Seed: {seed}")
    print(f"Channels: {len(channels):,}")
    print(f"Sales representatives: {len(sales_reps):,}")
    print(f"Products: {len(products):,}")
    print(f"Customers: {len(customers):,}")
    print(f"Orders: {len(orders):,}")
    print(f"Order items: {len(order_items):,}")
    print(f"Execution time: {elapsed:.2f} seconds")
    print("\nPipeline: PASSED")

if __name__ == "__main__":
    generate_all()