from src.features.customer_population import (
    generate_customer_population,
)


def generate_customer_profile(population):
    profile = population[
        [
            "customer_id",
            "snapshot_date",
            "channel_id",
            "region",
            "sales_rep_id",
            "acquisition_date",
        ]
    ].copy()

    profile["customer_tenure_days"] = (
        profile["snapshot_date"]
        - profile["acquisition_date"]
    ).dt.days

    return profile.drop(columns=["acquisition_date"])


if __name__ == "__main__":
    population = generate_customer_population()
    profile = generate_customer_profile(population)

    print(profile.shape)
    print(profile.head())