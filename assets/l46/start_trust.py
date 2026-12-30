# Makes the folder of lecture forty-six: the dbt project of the shop with a new night of data, and the task.
# It reads no folder of an earlier lecture, and it changes none. The models are here as lecture forty-five leaves them.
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

LOAD = '''# Fills the raw tables of the warehouse again: python load_raw.py
# In a company the ingestion does this. Two things in the data are wrong on purpose. The lecture finds them with tests.
# loaded_at is the time at which a row arrived here, in UTC. It is counted from the moment you run this file.
import random
from datetime import datetime, timedelta, timezone

import duckdb

numbers = random.Random(2027)
STATUSES = ["paid"] * 9 + ["Paid"] * 4 + ["PAID "] * 2 + ["cancelled"] * 2 + ["Cancelled", " CANCELLED"]
METHODS = ["cash"] * 5 + ["card"] * 3 + ["wallet"] * 2
PRODUCTS = [
    (1, "Tea 250 g", "Drinks", 4550), (2, "Rice 5 kg", "Food", 21000), (3, "Oil 1 L", "Food", 8000),
    (4, "Sugar 1 kg", "food ", 3850), (5, "Pasta 400 g", "Food", 1675), (6, "Soap 5 bars", "Home", 6200),
    (7, "Coffee 200 g", "DRINKS", 13500), (8, "Honey 500 g", "Food", 18000),
]
HOURS_AGO = {"orders": 2, "order_items": 2, "payments": 50, "products": 960}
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
orders.append(next(order for order in orders if order[0] == 1043))
items.append((1999, 1, 2, 4550))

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
    now = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
    for table, hours in HOURS_AGO.items():
        shop.execute(f"ALTER TABLE raw.{table} ADD COLUMN loaded_at TIMESTAMP")
        shop.execute(f"UPDATE raw.{table} SET loaded_at = ?", [now - timedelta(hours=hours)])
print(f"raw.orders       {len(orders)}")
print(f"raw.order_items  {len(items)}")
print(f"raw.payments     {len(payments)}")
print(f"raw.products     {len(PRODUCTS)}")
'''

ARRIVE = '''# The late files of one table arrive: python arrive.py payments
import sys
from datetime import datetime, timezone

import duckdb

table = sys.argv[1] if len(sys.argv) > 1 else ""
if table not in ("orders", "order_items", "payments", "products"):
    print("STOPPED: type orders, order_items, payments or products after the name of this file.")
    sys.exit(1)
with duckdb.connect("warehouse.duckdb") as shop:
    shop.execute(f"UPDATE raw.{table} SET loaded_at = ?", [datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)])
print(f"raw.{table} arrived now")
'''

SHOW = '''# Looks in the warehouse and in the files that dbt wrote, and changes nothing:
#   python show.py money                    the money of the report, and the money that was paid
#   python show.py order 1043               one order, as the source sent it
#   python show.py doc fct_daily_sales      what the docs say about a table (type dbt docs generate first)
#   python show.py comments fct_daily_sales what the warehouse itself says about a table
#   python show.py loaded                   how many hours ago each raw table got its last row
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import duckdb

what, name = (sys.argv[1:] + ["", ""])[:2]


def lines(rows):
    wide = [max(len(row[place]) for row in rows) for place in range(len(rows[0]))]
    for row in rows:
        print("  ".join(value.ljust(width) for value, width in zip(row, wide)).rstrip())


if what == "doc":
    catalog, manifest = [json.loads(Path("target", file).read_text(encoding="utf-8")) for file in ("catalog.json", "manifest.json")]
    said = manifest["nodes"][f"model.shop_dbt.{name}"]
    print(name, ":", said["description"] or "(nobody wrote it)")
    lines([[column, one["type"], said["columns"].get(column, {}).get("description") or "(nobody wrote it)"]
           for column, one in catalog["nodes"][f"model.shop_dbt.{name}"]["columns"].items()])
    sys.exit()

with duckdb.connect("warehouse.duckdb", read_only=True) as shop:
    ask = lambda question, *values: shop.execute(question, values).fetchall()
    if what == "money":
        report, paid = ask("SELECT (SELECT sum(money) FROM shop.fct_daily_sales), (SELECT sum(total_money) FROM shop.fct_daily_payments)")[0]
        print(f"report : {report} pounds")
        print(f"paid   : {paid} pounds")
        print("SAME" if report == paid else "NOT THE SAME")
    elif what == "order":
        lines([["id", "cust", "status", "order_ts"]] + [[str(value) for value in row] for row in ask("SELECT id, cust, status, order_ts FROM raw.orders WHERE id = ?", int(name))])
    elif what == "comments":
        print(name, ":", ask("SELECT comment FROM duckdb_tables() WHERE schema_name = 'shop' AND table_name = ?", name)[0][0] or "(empty)")
        lines([[column, said or "(empty)"] for column, said in ask("SELECT column_name, comment FROM duckdb_columns() WHERE schema_name = 'shop' AND table_name = ? ORDER BY column_index", name)])
    elif what == "loaded":
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        for table in ("orders", "order_items", "payments", "products"):
            hours = (now - ask(f"SELECT max(loaded_at) FROM raw.{table}")[0][0]).total_seconds() // 3600
            print(f"raw.{table:<12} {hours:>4.0f} hours ago")
    else:
        print("STOPPED: read the first lines of show.py")
        sys.exit(1)
'''

NIGHT = """# The night of the shop: bash night.sh
# set -e means: when one line fails, the lines after it do not run.
set -e
dbt source freshness
dbt build
echo "The report is ready"
"""

STG_ORDERS = """-- One row for each order. The names are clear, and the status has one spelling.
select
    id as order_id,
    cust as customer_id,
    lower(trim(status)) as status,
    cast(order_ts as date) as order_day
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
    cast(amount_piasters / 100.0 as decimal(12, 2)) as amount,
    cast(paid_ts as date) as paid_day
from {{ source('raw', 'payments') }}
"""

STG_PRODUCTS = """-- One row for each product. The category has one spelling, and the price is in pounds.
select
    id as product_id,
    title as product_name,
    lower(trim(cat)) as category,
    cast(list_price_piasters / 100.0 as decimal(12, 2)) as list_price
from {{ source('raw', 'products') }}
"""

INT_ORDER_TOTALS = """{{ config(materialized='ephemeral') }}
-- One row for each order that was not cancelled, with its units and its money.
with orders as (
    select * from {{ ref('stg_orders') }}
),
items as (
    select * from {{ ref('stg_order_items') }}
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

FCT_DAILY_SALES = """-- One row for each day. This is the table that the sales report reads.
select
    order_day,
    count(*) as orders,
    sum(units) as units,
    sum(money) as money
from {{ ref('int_order_totals') }}
group by order_day
"""

FCT_DAILY_PAYMENTS = """{% set methods = ['cash', 'card', 'wallet'] %}
-- One row for each day, with one column for the money of each payment method.
select
    paid_day,
    {% for method in methods %}
    sum(case when method = '{{ method }}' then amount else 0 end) as {{ method }}_money,
    {% endfor %}
    sum(amount) as total_money
from {{ ref('stg_payments') }}
group by paid_day
"""

FCT_PRODUCT_SALES = """-- One row for each product of the shop, with what it sold. Cancelled orders do not count.
with sold as (
    select
        items.product_id,
        sum(items.quantity) as units,
        sum(items.quantity * items.unit_price) as money
    from {{ ref('stg_order_items') }} as items
    join {{ ref('stg_orders') }} as orders on orders.order_id = items.order_id
    where orders.status <> 'cancelled'
    group by items.product_id
)
select
    products.product_id,
    products.product_name,
    products.category,
    coalesce(sold.units, 0) as units,
    coalesce(sold.money, 0) as money
from {{ ref('stg_products') }} as products
left join sold on sold.product_id = products.product_id
"""

CATEGORY_PRODUCTS = """-- One row for each category, with the number of its products.
select
    category,
    count(*) as products
from {{ ref('stg_products') }}
group by category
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
"""

STG_ORDERS_YML = """# What we promise about stg_orders. The tests go under each column.
models:
  - name: stg_orders
    columns:
      - name: order_id
"""

ITEMS_YML = """# What we promise about stg_order_items.
models:
  - name: stg_order_items
    columns:
      - name: order_id
        data_tests:
          - relationships:
              arguments:
"""

EQUAL = """-- The days on which the sales report and the payments do not have the same money.
select
    coalesce(sales.order_day, payments.paid_day) as day,
    sales.money,
    payments.total_money
from {{ ref('fct_daily_sales') }} as sales
full join {{ ref('fct_daily_payments') }} as payments on payments.paid_day = sales.order_day
"""

SALES_YML = """# What the columns of fct_daily_sales mean.
models:
  - name: fct_daily_sales
    columns:
      - name: order_day
      - name: orders
        description: How many orders the day had.
      - name: units
        description: How many pieces were sold, of all the products together.
      - name: money
"""

PAYMENTS_YML = """# What the columns of fct_daily_payments mean.
models:
  - name: fct_daily_payments
    description: One row for each day on which somebody paid.
    columns:
      - name: paid_day
        description: The day of the payment, and not the day of the order.
      - name: total_money
"""

WORDS = """{% docs pounds %}
Egyptian pounds, with two decimals. The source sends piasters, and staging divides them by 100.
{% enddocs %}
"""

FRESH_SOURCES = """# The tables that somebody else fills. dbt reads them, and never builds them.
sources:
  - name: raw
    config:
      loaded_at_field: loaded_at
      freshness:
    tables:
      - name: orders
      - name: order_items
      - name: payments
      - name: products
"""

TASK = """# Shop dbt, tests and docs: the task
Before anything else, in shop-dbt, with the internet on. It brings three libraries, and it can take some minutes:
  git init -b main
  python -m venv .venv
  source .venv/Scripts/activate
  python -m pip install -r needs.txt
In every new window, type source .venv/Scripts/activate first.

## Part one: the promises of the payments
1. models/staging/stg_payments.yml : the tests of stg_payments.
   payment_id : never repeated, and never empty
   order_id   : it is there in order_id of stg_orders
   method     : cash, card or wallet, and nothing else
2. tests/payment_above_zero.sql : a test of your own. It gives back each payment that has no money in it: zero pounds, or less.
   Its first column is payment_id.
Every test here stops the work. None of them only warns.
Then : dbt build, commit, python ../check_trust.py 1

## Part two: words and hours
1. models/marts/fct_product_sales.yml : a description of the table, and one of each column.
   The columns : product_id, product_name, category, units, money
   The table says what one row is. money says its unit. Each description has four words or more.
2. models/staging/sources.yml : order_items is needed early in the morning, so it has hours of its own.
   order_items : warn after 6 hours, error after 24 hours
   The other tables stay as they are at the end of the lecture.
Then : dbt build, commit, python ../check_trust.py 2
"""

files = {
    "TASK.md": TASK, "needs.txt": NEEDS, ".gitignore": IGNORE, "dbt_project.yml": PROJECT_YML, "profiles.yml": PROFILES,
    "load_raw.py": LOAD, "arrive.py": ARRIVE, "show.py": SHOW, "night.sh": NIGHT,
    "models/staging/stg_orders.sql": STG_ORDERS,
    "models/staging/stg_order_items.sql": STG_ORDER_ITEMS,
    "models/staging/stg_payments.sql": STG_PAYMENTS,
    "models/staging/stg_products.sql": STG_PRODUCTS,
    "models/intermediate/int_order_totals.sql": INT_ORDER_TOTALS,
    "models/marts/fct_daily_sales.sql": FCT_DAILY_SALES,
    "models/marts/fct_daily_payments.sql": FCT_DAILY_PAYMENTS,
    "models/marts/fct_product_sales.sql": FCT_PRODUCT_SALES,
    "models/marts/category_products.sql": CATEGORY_PRODUCTS,
    "macros/to_pounds.sql": TO_POUNDS,
    "models/staging/sources.yml": SOURCES, "models/staging/stg_orders.yml": STG_ORDERS_YML,
    "tests/.gitkeep": "",
    "later/stg_order_items.yml": ITEMS_YML, "later/sales_equal_payments.sql": EQUAL,
    "later/fct_daily_sales.yml": SALES_YML, "later/fct_daily_payments.yml": PAYMENTS_YML, "later/words.md": WORDS,
    "later/sources.yml": FRESH_SOURCES,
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
