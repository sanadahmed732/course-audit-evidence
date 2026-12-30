# FOR THE RECORDING ONLY. It holds the answers of the exercises, so do not give this file to learners.
# Puts the answers in shop-dbt, with one mistake that is there on purpose, and commits them. Run it from inside shop-dbt:
#   python ../camera_dbt.py 1   before page p20
#   python ../camera_dbt.py 2   before page q19
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-dbt"

files = {
    # Line 7 is wrong on purpose: the table has a typed name. Page p20 repairs it.
    "1": {
        "models/staging/stg_products.sql": """-- One row for each product. The category has one spelling, and the price is in pounds.
select
    id as product_id,
    title as product_name,
    lower(trim(cat)) as category,
    cast(list_price_piasters / 100.0 as decimal(12, 2)) as list_price
from raw.products
""",
        "models/category_products.sql": """-- One row for each category, with the number of its products.
select
    category,
    count(*) as products
from {{ ref('stg_products') }}
group by category
""",
    },
    # Line 19 is wrong on purpose: a product that nobody bought falls out. Page q19 repairs it.
    "2": {
        "models/marts/fct_product_sales.sql": """-- One row for each product of the shop, with what it sold. Cancelled orders do not count.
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
join sold on sold.product_id = products.product_id
""",
    },
}
messages = {"1": "Add the products and their categories", "2": "Add the sales of each product"}


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)


if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-dbt here.")
    sys.exit(1)
if sys.argv[1] == "2" and not (PROJECT / "models" / "marts").is_dir():
    print("STOPPED: there is no models/marts yet. Record page q03 first.")
    sys.exit(1)
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
