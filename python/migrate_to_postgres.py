
import os
import sqlite3
import psycopg2

from pathlib import Path
from psycopg2.extras import execute_values
from contextlib import closing

DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "retailiq.sqlite"
)

TABLES = [
    "customers",
    "products",
    "calendar",
    "orders",
    "order_lines"
]

SCHEMA = """
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    country TEXT NOT NULL
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT,
    category TEXT,
    list_price_cents INTEGER,
    unit_cost_cents INTEGER
);

CREATE TABLE calendar (
    date DATE PRIMARY KEY,
    year INTEGER,
    month TEXT
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(customer_id),
    order_date DATE REFERENCES calendar(date),
    status TEXT,
    channel TEXT,
    promised_days INTEGER,
    actual_days INTEGER
);

CREATE TABLE order_lines (
    line_id INTEGER PRIMARY KEY,
    order_id INTEGER REFERENCES orders(order_id),
    product_id INTEGER REFERENCES products(product_id),
    quantity INTEGER,
    discount_pct INTEGER,
    revenue_cents INTEGER,
    cost_cents INTEGER
);
"""

VIEWS = """
CREATE VIEW fact_sales AS
SELECT
    l.*,
    o.customer_id,
    o.order_date,
    o.status,
    o.channel
FROM order_lines l
JOIN orders o USING (order_id);

CREATE VIEW fact_orders AS
SELECT * FROM orders;
"""

INDEXES = """
CREATE INDEX idx_orders_customer
ON orders(customer_id);

CREATE INDEX idx_orders_date
ON orders(order_date);

CREATE INDEX idx_orders_status
ON orders(status);

CREATE INDEX idx_lines_order
ON order_lines(order_id);

CREATE INDEX idx_lines_product
ON order_lines(product_id);
"""

FINANCIAL_QUERY = """
SELECT
    SUM(revenue_cents),
    SUM(revenue_cents - cost_cents)
FROM fact_sales;
"""


def migrate():
    if not DB_PATH.exists():
        raise FileNotFoundError(DB_PATH)

    print("Starting RetailIQ migration...\n")

    with closing(sqlite3.connect(
        f"{DB_PATH.as_uri()}?mode=ro", uri=True
    )) as source:

        with closing(psycopg2.connect(
            dbname=os.getenv("PGDATABASE", "retailiq")
        )) as target:

            with target:
                with target.cursor() as cursor:

                    cursor.execute(SCHEMA)

                    for table in TABLES:

                        source_cursor = source.execute(
                            f"SELECT * FROM {table}"
                        )

                        rows = source_cursor.fetchall()

                        columns = [
                            col[0]
                            for col in source_cursor.description
                        ]

                        column_names = ", ".join(columns)

                        query = (
                            f"INSERT INTO {table} "
                            f"({column_names}) VALUES %s"
                        )

                        execute_values(
                            cursor,
                            query,
                            rows,
                            page_size=1000
                        )

                        cursor.execute(
                            f"SELECT COUNT(*) FROM {table}"
                        )

                        target_count = cursor.fetchone()[0]

                        if target_count != len(rows):
                            raise ValueError(
                                f"Row count mismatch: {table}"
                            )

                        print(
                            f"{table}: "
                            f"{target_count:,} rows migrated"
                        )

                    cursor.execute(VIEWS)
                    cursor.execute(INDEXES)

                    source_totals = source.execute(
                        FINANCIAL_QUERY
                    ).fetchone()

                    cursor.execute(FINANCIAL_QUERY)
                    target_totals = cursor.fetchone()

                    if source_totals != target_totals:
                        raise ValueError(
                            "Financial reconciliation failed"
                        )

                    revenue, profit = target_totals

                    print("\nFinancial validation")
                    print(f"Revenue: EUR {revenue / 100:,.2f}")
                    print(f"Gross profit: EUR {profit / 100:,.2f}")
                    print(
                        f"Gross margin: "
                        f"{profit / revenue * 100:.2f}%"
                    )

    print("\nMigration completed successfully!")
    print("SQLite and PostgreSQL totals match.")


if __name__ == "__main__":
    migrate()
