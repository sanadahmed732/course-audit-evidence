# Makes the folder of lecture forty-seven: the dbt project of the shop, the nights that arrive one by one, and the task.
# It reads no folder of an earlier lecture, and it changes none. The models have the names of lecture forty-six.
# There is no password here: DuckDB is a file on your own disk. All data is made up (seed 2027). Screen output is ASCII only.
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
snapshot-paths: ["snapshots"]

flags:

  send_anonymous_usage_stats: false
  use_colors: false

models:
  shop_dbt:
    staging:
      +materialized: view
    marts:
      +materialized: table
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

ARRIVE = '''# One night of the shop arrives in the raw tables: python arrive.py 1
# In a company the ingestion does this. The nights go in order, from 1 to 8. Night 1 is the first load, with two weeks in it.
# loaded_at is the time at which a row arrived here. It is a fixed date, so everybody sees the same numbers.
import random
import sys
from datetime import datetime, timedelta

import duckdb

PRODUCTS = [

    (1, "Tea 250 g", "Drinks", 4550), (2, "Rice 5 kg", "Food", 21000), (3, "Oil 1 L", "Food", 8000), (4, "Sugar 1 kg", "Food", 3850),
    (5, "Pasta 400 g", "Food", 1675), (6, "Soap 5 bars", "Home", 6200), (7, "Coffee 200 g", "Drinks", 13500),
]
CUSTOMERS = [
    (1, "Mona", "East"), (2, "Karim", "West"), (3, "Salma", "East"), (4, "Omar", "Center"), (5, "Nour", "West"), (6, "Hany", "Center"),
    (7, "Laila", "East"), (8, "Tarek", "West"), (9, "Dina", "Center"), (10, "Sami", "East"), (11, "Heba", "West"), (12, "Adel", "Center"),
]
# The orders of each night: the first number, the last number, the first day of December, and how many days.
ORDERS = {1: (1001, 1600, 1, 14), 2: (1601, 1640, 15, 1), 3: (1641, 1680, 16, 1), 4: (1681, 1720, 17, 1), 6: (1722, 1761, 19, 1)}
CANCELLED = {3: 1007, 4: 1021}


def orders_of(night):
    """Each night has numbers of its own, so one night is the same each time."""
    numbers = random.Random(2027 + night)
    first, last, day, days = ORDERS.get(night, (0, -1, 1, 1))

    orders, items, payments = [], [], []
    wanted = [(number, datetime(2026, 12, day, 9) + timedelta(days=numbers.randrange(days), minutes=numbers.randrange(780))) for number in range(first, last + 1)]
    if night == 4:
        wanted.append((1721, datetime(2026, 12, 12, 20, 15)))  # The phone was offline for five days, so this order is late.
    for number, when in wanted:
        status = "cancelled" if numbers.randrange(10) == 0 and number not in (1007, 1021, 1721) else "paid"
        orders.append((number, numbers.randrange(1, 13), status, when))
        total = 0
        for product in numbers.sample(PRODUCTS, numbers.randrange(1, 5)):
            quantity = numbers.randrange(1, 6)
            items.append((number, product[0], quantity, product[3]))
            total += quantity * product[3]
        if status == "paid":
            payments.append((number + 5000, number, numbers.choice(["cash", "card", "wallet"]), total, when + timedelta(minutes=5)))
    return orders, items, payments



night = int(sys.argv[1]) if len(sys.argv) == 2 and sys.argv[1] in "12345678" else 0
if not night:
    print("STOPPED: type a night from 1 to 8 after the name of this file.")
    sys.exit(1)
stamp = datetime(2026, 12, 14 + night, 2)
with duckdb.connect("warehouse.duckdb") as shop:
    shop.execute("CREATE SCHEMA IF NOT EXISTS raw")
    shop.execute("CREATE TABLE IF NOT EXISTS raw.nights (night INTEGER)")
    done = shop.execute("SELECT coalesce(max(night), 0) FROM raw.nights").fetchone()[0]
    if night <= done:
        print(f"Night {night} is already here. Nothing was changed.")
        sys.exit()
    if night > done + 1:
        print(f"STOPPED: night {done + 1} comes first.")
        sys.exit(1)

    if night == 1:
        shop.execute("CREATE TABLE raw.orders (id INTEGER, cust INTEGER, status VARCHAR, order_ts TIMESTAMP, loaded_at TIMESTAMP)")
        shop.execute("CREATE TABLE raw.order_items (order_no INTEGER, prod INTEGER, qty INTEGER, unit_price_piasters INTEGER, loaded_at TIMESTAMP)")
        shop.execute("CREATE TABLE raw.payments (id INTEGER, order_no INTEGER, method VARCHAR, amount_piasters INTEGER, paid_ts TIMESTAMP, loaded_at TIMESTAMP)")
        shop.execute("CREATE TABLE raw.products (id INTEGER, title VARCHAR, cat VARCHAR, list_price_piasters INTEGER, loaded_at TIMESTAMP)")
        shop.execute("CREATE TABLE raw.customers (id INTEGER, name VARCHAR, area VARCHAR, changed_at TIMESTAMP, loaded_at TIMESTAMP)")
        shop.executemany("INSERT INTO raw.products VALUES (?, ?, ?, ?, ?)", [(*product, stamp) for product in PRODUCTS])
        shop.executemany("INSERT INTO raw.customers VALUES (?, ?, ?, ?, ?)", [(*customer, datetime(2026, 11, 1, 10), stamp) for customer in CUSTOMERS])
    orders, items, payments = orders_of(night)
    if orders:
        shop.executemany("INSERT INTO raw.orders VALUES (?, ?, ?, ?, ?)", [(*order, stamp) for order in orders])
        shop.executemany("INSERT INTO raw.order_items VALUES (?, ?, ?, ?, ?)", [(*item, stamp) for item in items])
        shop.executemany("INSERT INTO raw.payments VALUES (?, ?, ?, ?, ?, ?)", [(*payment, stamp) for payment in payments])
    print(f"Night {night}: {len(orders)} new orders")
    # The source keeps only today: a change is written over the old value.
    if night in CANCELLED:

        shop.execute("UPDATE raw.orders SET status = 'cancelled', loaded_at = ? WHERE id = ?", [stamp, CANCELLED[night]])
        print(f"Night {night}: order {CANCELLED[night]} was cancelled")
    if night == 5:
        shop.execute("UPDATE raw.customers SET area = 'West', changed_at = '2026-12-18 15:00:00', loaded_at = ? WHERE id = 1", [stamp])
        print("Night 5: customer 1 moved to West")
    if night == 7:
        shop.execute("DELETE FROM raw.customers WHERE id = 9")
        print("Night 7: customer 9 closed her account")
    if night == 8:
        shop.execute("UPDATE raw.products SET list_price_piasters = 4800, loaded_at = ? WHERE id = 1", [stamp])
        print("Night 8: product 1 has a new price")
    shop.execute("INSERT INTO raw.nights VALUES (?)", [night])
'''

SHOW = '''# Looks in the warehouse, and changes nothing:
#   python show.py rows           the rows, the orders and the money of fct_orders

#   python show.py nights         the rows of fct_orders, by the night in which they arrived
#   python show.py order 1007     one order in fct_orders
#   python show.py columns        the columns of fct_orders
#   python show.py customer 1     one customer, as the source has it now
#   python show.py history 1      one customer, in customers_history
#   python show.py prices 1       one product, in products_history
#   python show.py areas          the money of each area
import sys

import duckdb

what, number = (sys.argv[1:] + ["", "0"])[:2]


def lines(names, rows):
    rows = [names] + [["" if value is None else str(value) for value in row] for row in rows]

    wide = [max(len(row[place]) for row in rows) for place in range(len(names))]
    for row in rows:
        print("  ".join(value.ljust(width) for value, width in zip(row, wide)).rstrip())


with duckdb.connect("warehouse.duckdb", read_only=True) as shop:
    ask = lambda question, *values: shop.execute(question, values).fetchall()
    if what == "rows":
        rows, orders, money = ask("SELECT count(*), count(DISTINCT order_id), sum(money) FROM shop.fct_orders")[0]
        print(f"rows   : {rows}")
        print(f"orders : {orders}")
        print(f"money  : {money} pounds")
    elif what == "nights":
        lines(["arrived", "rows"], ask("SELECT cast(loaded_at AS DATE), count(*) FROM shop.fct_orders GROUP BY 1 ORDER BY 1"))
    elif what == "order":
        lines(["order_id", "status", "money", "arrived"], ask("SELECT order_id, status, money, cast(loaded_at AS DATE) FROM shop.fct_orders WHERE order_id = ? ORDER BY loaded_at", int(number)))

    elif what == "columns":
        print(", ".join(row[0] for row in ask("SELECT column_name FROM duckdb_columns() WHERE schema_name = 'shop' AND table_name = 'fct_orders' ORDER BY column_index")))
    elif what == "customer":
        lines(["id", "name", "area", "changed"], ask("SELECT id, name, area, cast(changed_at AS DATE) FROM raw.customers WHERE id = ?", int(number)))
    elif what == "history":
        lines(["id", "name", "area", "from", "to"], ask("SELECT id, name, area, cast(dbt_valid_from AS DATE), cast(dbt_valid_to AS DATE) FROM shop_history.customers_history WHERE id = ? ORDER BY dbt_valid_from", int(number)))
    elif what == "prices":
        lines(["id", "title", "piasters", "from", "to"], ask("SELECT id, title, list_price_piasters, cast(dbt_valid_from AS DATE), cast(dbt_valid_to AS DATE) FROM shop_history.products_history WHERE id = ? ORDER BY dbt_valid_from", int(number)))
    elif what == "areas":
        rows = ask("SELECT area, orders, money FROM shop.fct_area_sales ORDER BY area")
        lines(["area", "orders", "money"], rows + [("all", sum(row[1] for row in rows), sum(row[2] for row in rows))])
    else:
        print("STOPPED: read the first lines of show.py")
        sys.exit(1)
'''


STG_ORDERS = """-- One row for each order, as the source has it now.
select
    id as order_id,
    cust as customer_id,
    lower(trim(status)) as status,
    cast(order_ts as date) as order_day,
    loaded_at
from {{ source('raw', 'orders') }}
"""

STG_ORDER_ITEMS = """-- One row for each product in an order. The price is in pounds.
select
    order_no as order_id,
    prod as product_id,
    qty as quantity,
    {{ to_pounds('unit_price_piasters') }} as unit_price

from {{ source('raw', 'order_items') }}
"""

STG_PAYMENTS = """-- One row for each payment. The amount is in pounds.
select
    id as payment_id,
    order_no as order_id,
    method,
    {{ to_pounds('amount_piasters') }} as amount,
    cast(paid_ts as date) as paid_day,
    loaded_at
from {{ source('raw', 'payments') }}
"""

FCT_ORDERS = """-- One row for each order, with its units and its money. Cancelled orders are here too.
with items as (

    select order_id, sum(quantity) as units, sum(quantity * unit_price) as money
    from {{ ref('stg_order_items') }}
    group by order_id
)
select
    orders.order_id,
    orders.customer_id,
    orders.status,
    orders.order_day,
    items.units,
    items.money,
    orders.loaded_at
from {{ ref('stg_orders') }} as orders
join items on items.order_id = orders.order_id
"""


FCT_ORDERS_YML = """# What we promise about fct_orders.
models:
  - name: fct_orders
    description: One row for each order. Cancelled orders are here too.
    columns:
      - name: order_id
        data_tests:
          - unique
          - not_null
"""

FCT_DAILY_SALES = """-- One row for each day. This is the table that the sales report reads.
select
    order_day,
    count(*) as orders,
    sum(money) as money

from {{ ref('fct_orders') }}
where status <> 'cancelled'
group by order_day
"""

TO_POUNDS = """{% macro to_pounds(column) %}cast({{ column }} / 100.0 as decimal(12, 2)){% endmacro %}
"""

SOURCES = """# The tables that somebody else fills. dbt reads them, and never builds them.
sources:
  - name: raw
    tables:
      - name: orders
      - name: order_items
      - name: payments
      - name: products

      - name: customers
"""

HISTORY = """# Each customer, with the old rows too. The app keeps only today.
snapshots:
  - name: customers_history
    relation: source('raw', 'customers')
    config:
      schema: history
"""

AREAS = """-- The money of each area. Cancelled orders do not count.
select
    customers.area,
    count(*) as orders,
    sum(orders.money) as money

from {{ ref('fct_orders') }} as orders
join {{ ref('customers_history') }} as customers
    on customers.id = orders.customer_id
    and customers.dbt_valid_to is null
where orders.status <> 'cancelled'
group by customers.area
"""

TASK = """# Shop dbt, incremental and snapshots: the task
Before anything else, in shop-dbt, with the internet on. It brings three libraries, and it can take some minutes:
  git init -b main
  python -m venv .venv
  source .venv/Scripts/activate
  python -m pip install -r needs.txt
In every new window, type source .venv/Scripts/activate first.


## Part one: the payments, night by night
1. models/marts/fct_payments.sql : one row for each payment, from stg_payments.
   The columns : payment_id, order_id, method, amount, paid_day, loaded_at
   It is incremental. A new night brings only what arrived after the last one.
   A payment that comes back with another amount takes the place of its old row.
   A payment can arrive days after it was paid, and it has to be here too.
2. models/marts/fct_payments.yml : payment_id is never repeated, and never empty.
Then : dbt build, commit, python ../check_grow.py 1

## Part two: the prices, with their past
1. snapshots/products_history.yml : a snapshot of the source table products, in the schema history.
   products has no column that says when a row changed.
   A new price makes a new row. A new category makes a new row. A new title alone does not.
2. models/marts/prices_now.sql : one row for each product, with the price of today, from products_history.
   The columns : product_id, product_name, list_price. The price is in pounds.
Then : dbt build, commit, python ../check_grow.py 2

To see it work : python arrive.py 8, dbt snapshot, python show.py prices 1
"""

files = {
    "TASK.md": TASK, "needs.txt": NEEDS, ".gitignore": IGNORE, "dbt_project.yml": PROJECT_YML, "profiles.yml": PROFILES,
    "arrive.py": ARRIVE, "show.py": SHOW,
    "models/staging/sources.yml": SOURCES,
    "models/staging/stg_orders.sql": STG_ORDERS,
    "models/staging/stg_order_items.sql": STG_ORDER_ITEMS,
    "models/staging/stg_payments.sql": STG_PAYMENTS,
    "models/marts/fct_orders.sql": FCT_ORDERS, "models/marts/fct_orders.yml": FCT_ORDERS_YML,
    "models/marts/fct_daily_sales.sql": FCT_DAILY_SALES,
    "macros/to_pounds.sql": TO_POUNDS,
    "snapshots/.gitkeep": "",
    "later/customers_history.yml": HISTORY, "later/fct_area_sales.sql": AREAS,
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
