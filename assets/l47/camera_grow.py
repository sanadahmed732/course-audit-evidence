# FOR THE RECORDING ONLY. It holds the answers of the exercises, so do not give this file to learners.
# Puts the answers in shop-dbt, with one mistake that is there on purpose, and commits them. Run it from inside shop-dbt:
#   python ../camera_grow.py 1   before page p20
#   python ../camera_grow.py 2   before page q18
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-dbt"

files = {
    # Line 6 of fct_payments.sql is wrong on purpose: it asks about the day of the payment, so a late one is lost. Page p20 repairs it.
    "1": {
        "models/marts/fct_payments.sql": """-- One row for each payment. A night adds only what arrived after the last one.
{{ config(materialized='incremental', unique_key='payment_id') }}

select payment_id, order_id, method, amount, paid_day, loaded_at
from {{ ref('stg_payments') }}
{% if is_incremental() %}
where paid_day > (select max(paid_day) from {{ this }})
{% endif %}
""",
        "models/marts/fct_payments.yml": """# What we promise about fct_payments.
models:
  - name: fct_payments
    description: One row for each payment, by the time at which it arrived.
    columns:
      - name: payment_id
        data_tests:
          - unique
          - not_null
""",

    },
    # Line 9 of products_history.yml is wrong on purpose: it does not look at the price. Page q18 repairs it.
    "2": {
        "snapshots/products_history.yml": """# Each product, with its old prices too. The source has no column that says when a row changed.
snapshots:
  - name: products_history
    relation: source('raw', 'products')
    config:
      schema: history
      unique_key: id
      strategy: check
      check_cols: ['cat']
""",
        "models/marts/prices_now.sql": """-- One row for each product, with the price of today. The old prices stay in products_history.
select
    id as product_id,

    title as product_name,
    {{ to_pounds('list_price_piasters') }} as list_price
from {{ ref('products_history') }}
where dbt_valid_to is null
""",
    },
}
messages = {"1": "Add the payments night by night", "2": "Keep the past of the prices"}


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
if sys.argv[1] == "2" and not (PROJECT / "snapshots" / "customers_history.yml").is_file():
    print("STOPPED: there is no snapshots/customers_history.yml yet. Record page q04 first.")
    sys.exit(1)
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
