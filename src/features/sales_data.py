import pandas as pd

from src.etl.db_connection import get_engine


def load_sales_data():
    engine = get_engine()

    query = """
        SELECT
            s.*,
            p.category,
            p.price_tier
        FROM pharma.vw_sales_detail s
        JOIN pharma.products p
            ON s.product_id = p.product_id
        ORDER BY s.order_date, s.order_id
    """

    try:
        sales = pd.read_sql(query, engine)
    finally:
        engine.dispose()

    sales["order_date"] = pd.to_datetime(
        sales["order_date"]
    )

    return sales


if __name__ == "__main__":
    sales = load_sales_data()

    print(sales.shape)
    print(sales.columns.tolist())
    print(sales["net_sales"].sum())