# Makes the folder of lecture forty-five: a small shop warehouse in one DuckDB file, an empty dbt project on top of it, and the task.
# It reads no folder of an earlier lecture, and it changes none. There is no password here: DuckDB is a file on your own disk.
# All data is made up (seed 2027). Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE / "shop-dbt"

NEEDS = """dbt-core==1.12.8
dbt-duckdb==1.12.0
duckdb==2.0.1
"""

IGNORE = """.venv/
target/
logs/
dbt_packages/
*.duckdb
__pycache__/
.user.yml
"""

PROJECT_YML = """# The dbt project of the shop. dbt reads this file first.
name: shop_dbt
version: "1.0"
profile: shop
model-paths: ["models"]
macro-paths: ["macros"]

flags:
  send_anonymous_usage_stats: false
  use_colors: false

models:
  shop_dbt:
    staging:
      +materialized: view
"""

PROFILES = """# How dbt reaches the warehouse. A real server would need a password here, and then this file stays out of Git.
shop:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: warehouse.duckdb
      schema: shop
      threads: 1
"""

LOAD = '''# Fills the raw tables of the warehouse again: python load_raw.py
# In a company the ingestion does this. The names and the spelling are bad on purpose, as the source sends them.
import random
from datetime import datetime, timedelta

import duckdb

numbers = random.Random(2027)
STATUSES = ["paid"] * 9 + ["Paid"] * 4 + ["PAID "] * 2 + ["cancelled"] * 2 + ["Cancelled", " CANCELLED"]
METHODS = ["cash"] * 5 + ["card"] * 3 + ["wallet"] * 2
PRODUCTS = [
    (1, "Tea 250 g", "Drinks", 4550), (2, "Rice 5 kg", "Food", 21000), (3, "Oil 1 L", "Food", 8000),
    (4, "Sugar 1 kg", "food ", 3850), (5, "Pasta 400 g", "Food", 1675), (6, "Soap 5 bars", "Home", 6200),
    (7, "Coffee 200 g", "DRINKS", 13500), (8, "Honey 500 g", "Food", 18000),
]
orders, items, payments = [], [], []
for number in range(1001, 1601):
    when = datetime(2026, 12, 1, 9) + timedelta(days=numbers.randrange(14), minutes=numbers.randrange(780))
    status = numbers.choice(STATUSES)
    orders.append((number, numbers.randrange(1, 121), status, when))
    total = 0
    for product in numbers.sample(PRODUCTS[:7], numbers.randrange(1, 5)):
        quantity = numbers.randrange(1, 6)
        items.append((number, product[0], quantity, product[3]))
        total += quantity * product[3]
    if status.strip().lower() == "paid":
        payments.append((len(payments) + 1, number, numbers.choice(METHODS), total, when + timedelta(minutes=5)))

with duckdb.connect("warehouse.duckdb") as shop:
    shop.execute("CREATE SCHEMA IF NOT EXISTS raw")
    shop.execute("CREATE OR REPLACE TABLE raw.orders (id INTEGER, cust INTEGER, status VARCHAR, order_ts TIMESTAMP)")
    shop.execute("CREATE OR REPLACE TABLE raw.order_items (order_no INTEGER, prod INTEGER, qty INTEGER, unit_price_piasters INTEGER)")
    shop.execute("CREATE OR REPLACE TABLE raw.payments (id INTEGER, order_no INTEGER, method VARCHAR, amount_piasters INTEGER, paid_ts TIMESTAMP)")
    shop.execute("CREATE OR REPLACE TABLE raw.products (id INTEGER, title VARCHAR, cat VARCHAR, list_price_piasters INTEGER)")
    shop.executemany("INSERT INTO raw.orders VALUES (?, ?, ?, ?)", orders)
    shop.executemany("INSERT INTO raw.order_items VALUES (?, ?, ?, ?)", items)
    shop.executemany("INSERT INTO raw.payments VALUES (?, ?, ?, ?, ?)", payments)
    shop.executemany("INSERT INTO raw.products VALUES (?, ?, ?, ?)", PRODUCTS)
print(f"raw.orders       {len(orders)}")
print(f"raw.order_items  {len(items)}")
print(f"raw.payments     {len(payments)}")
print(f"raw.products     {len(PRODUCTS)}")
'''

SHOW = '''# Looks in the warehouse, and changes nothing:
#   python show.py statuses raw.orders      each spelling of the status, and how many orders
#   python show.py built                    what dbt built, and whether it is a view or a table
#   python show.py fct_daily_sales          the first five rows of something that dbt built
import sys

import duckdb

what = sys.argv[1] if len(sys.argv) > 1 else "built"
with duckdb.connect("warehouse.duckdb", read_only=True) as shop:
    if what == "statuses":
        rows = shop.execute(f"SELECT status, count(*) FROM {sys.argv[2]} GROUP BY status ORDER BY status").fetchall()
        for status, orders in rows:
            print(f"[{status}]".ljust(14), orders)
    elif what == "built":
        rows = shop.execute("""SELECT CASE table_type WHEN 'VIEW' THEN 'view' ELSE 'table' END, table_name
                               FROM information_schema.tables WHERE table_schema = 'shop' ORDER BY table_name""").fetchall()
        for kind, name in rows:
            print(kind.ljust(6), name)
        if not rows:
            print("nothing yet")
    else:
        found = shop.execute(f"SELECT * FROM shop.{what} ORDER BY 1 LIMIT 5")
        names = [column[0] for column in found.description]
        rows = [[str(value) for value in row] for row in found.fetchall()]
        wide = [max(len(line[place]) for line in [names, *rows]) for place in range(len(names))]
        for line in [names, *rows]:
            print("  ".join(value.ljust(width) for value, width in zip(line, wide)).rstrip())
'''

FRESH = '''# Removes everything that dbt built, and leaves the raw tables alone: python fresh.py
# After it, dbt run has to build the whole project from nothing, as on a new machine.
import duckdb

with duckdb.connect("warehouse.duckdb") as shop:
    shop.execute("DROP SCHEMA IF EXISTS shop CASCADE")
print("Removed : all that dbt built")
print("Kept    : the raw tables")
'''

STG_ORDERS = """-- One row for each order. The names are clear, and the status has one spelling.
select
    id as order_id,
    cust as customer_id,
    cast(order_ts as date) as order_day
from raw.orders
"""

SOURCES = """# The tables that somebody else fills. dbt reads them, and never builds them.
sources:
  - name: raw
    tables:
      - name: orders
      - name: order_items
      - name: payments
      - name: products
"""

DAILY_ORDERS = """-- One row for each day, with the orders that were not cancelled.
select
    order_day,
    count(*) as orders
from shop.stg_orders
where status <> 'cancelled'
group by order_day
"""

STG_ITEMS = """-- One row for each product in an order. The price is in pounds.
select
    order_no as order_id,
    prod as product_id,
    qty as quantity,
    cast(unit_price_piasters / 100.0 as decimal(12, 2)) as unit_price
from {{ source('raw', 'order_items') }}
"""

STG_PAYMENTS = """-- One row for each payment. The amount is in pounds.
select
    id as payment_id,
    order_no as order_id,
    method,
    cast(amount_piasters / 100.0 as decimal(12, 2)) as amount,
    cast(paid_ts as date) as paid_day
from {{ source('raw', 'payments') }}
"""

INT_TOTALS = """-- One row for each order that was not cancelled, with its units and its money.
with orders as (
),
items as (
)
select
    orders.order_id,
    orders.order_day,
    sum(items.quantity) as units,
    sum(items.quantity * items.unit_price) as money
from orders
join items on items.order_id = orders.order_id
where orders.status <> 'cancelled'
group by orders.order_id, orders.order_day
"""

FCT_SALES = """-- One row for each day. This is the table that the sales report reads.
select
    order_day,
    count(*) as orders,
    sum(units) as units,
    sum(money) as money
from {{ ref('int_order_totals') }}
group by order_day
"""

FCT_PAYMENTS = """-- One row for each day, with one column for the money of each payment method.
select
    paid_day,
    sum(case when method = '{{ method }}' then amount else 0 end) as {{ method }}_money,
    sum(amount) as total_money
from {{ ref('stg_payments') }}
group by paid_day
"""

TO_POUNDS = """{% macro to_pounds(column) %}cast({{ column }} / 100.0 as decimal(12, 2)){% endmacro %}
"""

TASK = """# Shop dbt: the task
Before anything else, in shop-dbt, with the internet on. It brings three libraries, and it can take some minutes:
  git init -b main
  python -m venv .venv
  source .venv/Scripts/activate
  python -m pip install -r needs.txt
In every new window, type source .venv/Scripts/activate first.

## Part one: two models
1. models/staging/stg_products.sql : one row for each product, from the source, never from a typed table name.
   Columns, in this order : product_id, product_name, category, list_price
   category has one spelling : small letters, no spaces around it. list_price is in pounds, with two decimals.
2. models/category_products.sql : one row for each category, on top of stg_products.
   Columns, in this order : category, products
Then : dbt run, commit, python ../check_dbt.py 1

## Part two: one mart
models/marts/fct_product_sales.sql : one row for each product of the shop, built as a table.
   Columns, in this order : product_id, product_name, category, units, money
   Cancelled orders do not count. A product that nobody bought is there too, with 0 units and 0 money.
   It reads staging and intermediate models. It never reads a source.
Then : dbt run, commit, python ../check_dbt.py 2
"""

files = {
    "TASK.md": TASK, "needs.txt": NEEDS, ".gitignore": IGNORE,
    "dbt_project.yml": PROJECT_YML, "profiles.yml": PROFILES,
    "load_raw.py": LOAD, "show.py": SHOW, "fresh.py": FRESH,
    "models/staging/stg_orders.sql": STG_ORDERS,
    "macros/.gitkeep": "",
    "later/sources.yml": SOURCES, "later/daily_orders.sql": DAILY_ORDERS,
    "later/two/staging/stg_order_items.sql": STG_ITEMS, "later/two/staging/stg_payments.sql": STG_PAYMENTS,
    "later/two/intermediate/int_order_totals.sql": INT_TOTALS, "later/two/marts/fct_daily_sales.sql": FCT_SALES,
    "later/fct_daily_payments.sql": FCT_PAYMENTS, "later/to_pounds.sql": TO_POUNDS,
}

if PROJECT.exists():
    print("STOPPED: shop-dbt is already here. Nothing was changed.")
    sys.exit(1)
for name, text in files.items():
    path = PROJECT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")
print("Made  : shop-dbt")
print("Data  : made up, seed 2027")
