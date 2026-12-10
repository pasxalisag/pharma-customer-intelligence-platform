import pandas as pd

from src.etl.db_connection import get_engine
from src.features.generate_snapshots import generate_snapshot_dates


def generate_customer_population():
    engine = get_engine()

    try:
        customers = pd.read_sql(
            "SELECT * FROM pharma.customers",
            engine,
        )
    finally:
        engine.dispose()

    customers["acquisition_date"] = pd.to_datetime(
        customers["acquisition_date"]
    )

    snapshots = pd.DataFrame({
        "snapshot_date": pd.to_datetime(generate_snapshot_dates())
    })

    population = customers.merge(snapshots, how="cross")

    population = population[
        population["acquisition_date"] <= population["snapshot_date"]
    ].copy()

    return population.reset_index(drop=True)

def validate_customer_population(population):
    assert not population.duplicated(
        subset=["customer_id", "snapshot_date"]
    ).any()

    assert (
        population["acquisition_date"]
        <= population["snapshot_date"]
    ).all()

    assert population["snapshot_date"].nunique() == 25

    assert len(population) == 36785

    print("Customer population validation passed.")

if __name__ == "__main__":
    population = generate_customer_population()

    print(f"Total records: {len(population):,}")
    print(population.groupby("snapshot_date").size())

    validate_customer_population(population)