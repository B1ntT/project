"""Скрипт для заполнения таблиц базы данных north."""

import csv
import os
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "north_data"


def connect():
    params = {"dbname": os.getenv("PGDATABASE", "north")}
    for key, env_name in (
        ("user", "PGUSER"),
        ("password", "PGPASSWORD"),
        ("host", "PGHOST"),
        ("port", "PGPORT"),
    ):
        value = os.getenv(env_name)
        if value:
            params[key] = value
    return psycopg2.connect(**params)


def load_rows(filename):
    with (DATA_DIR / filename).open(encoding="utf-8", newline="") as file:
        yield from csv.DictReader(file)


def load_customers(cursor):
    rows = [
        (
            row["customer_id"],
            row["company_name"],
            row["contact_name"],
        )
        for row in load_rows("customers_data.csv")
    ]
    execute_values(
        cursor,
        """
        INSERT INTO customers (customer_id, company_name, contact_name)
        VALUES %s
        ON CONFLICT (customer_id) DO NOTHING
        """,
        rows,
    )


def load_employees(cursor):
    rows = [
        (
            int(row["employee_id"]),
            row["first_name"],
            row["last_name"],
            row["title"],
            row["birth_date"],
            row["notes"],
        )
        for row in load_rows("employees_data.csv")
    ]
    execute_values(
        cursor,
        """
        INSERT INTO employees (
            employee_id, first_name, last_name, title, birth_date, notes
        )
        VALUES %s
        ON CONFLICT (employee_id) DO NOTHING
        """,
        rows,
    )


def load_orders(cursor):
    rows = [
        (
            int(row["order_id"]),
            row["customer_id"],
            int(row["employee_id"]),
            row["order_date"],
            row["ship_city"],
        )
        for row in load_rows("orders_data.csv")
    ]
    execute_values(
        cursor,
        """
        INSERT INTO orders (
            order_id, customer_id, employee_id, order_date, ship_city
        )
        VALUES %s
        ON CONFLICT (order_id) DO NOTHING
        """,
        rows,
    )


def main():
    connection = connect()
    try:
        with connection:
            with connection.cursor() as cursor:
                load_customers(cursor)
                load_employees(cursor)
                load_orders(cursor)
    finally:
        connection.close()


if __name__ == "__main__":
    main()
