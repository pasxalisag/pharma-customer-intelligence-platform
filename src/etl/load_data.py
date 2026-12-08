"""Load synthetic datasets into PostgreSQL."""

from psycopg import sql

from config.settings import RAW_DATA_DIR
from src.etl.db_connection import get_connection


TABLE_LOAD_ORDER = (
    "channels",
    "sales_reps",
    "products",
    "customers",
    "orders",
    "order_items",
)


def load_table(conn, table_name):
    file_path = RAW_DATA_DIR / f"{table_name}.csv"

    if not file_path.is_file():
        raise FileNotFoundError(file_path)

    query = sql.SQL(
        "COPY {}.{} FROM STDIN WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')"
    ).format(
        sql.Identifier("pharma"),
        sql.Identifier(table_name)
    )

    with conn.cursor() as cursor:
        with cursor.copy(query) as copy:
            with file_path.open("rb") as file:
                while chunk := file.read(65536):
                    copy.write(chunk)

    print(f"Loaded: {table_name}")


def clear_tables(conn):
    with conn.cursor() as cursor:
        for table_name in reversed(TABLE_LOAD_ORDER):
            query = sql.SQL("DELETE FROM {}.{}").format(
                sql.Identifier("pharma"),
                sql.Identifier(table_name)
            )

            cursor.execute(query)

    print("Existing records cleared.")

def validate_row_counts(conn):
    import csv

    with conn.cursor() as cursor:
        for table_name in TABLE_LOAD_ORDER:
            file_path = RAW_DATA_DIR / f"{table_name}.csv"

            with file_path.open(encoding="utf-8", newline="") as file:
                reader = csv.reader(file)
                next(reader)
                expected = sum(1 for _ in reader)

            query = sql.SQL("SELECT COUNT(*) FROM {}.{}").format(
                sql.Identifier("pharma"),
                sql.Identifier(table_name)
            )

            cursor.execute(query)
            actual = cursor.fetchone()[0]

            if actual != expected:
                raise ValueError(
                    f"{table_name}: expected {expected}, found {actual}"
                )

            print(f"{table_name}: {actual:,} rows - PASSED")

def load_all():
    with get_connection() as conn:
        clear_tables(conn)

        for table_name in TABLE_LOAD_ORDER:
            load_table(conn, table_name)

        validate_row_counts(conn)

    print("ETL pipeline completed successfully.")

if __name__ == "__main__":
    load_all()