# FOR THE RECORDING ONLY. It holds the answers of the exercises, so do not give this file to learners.
# Puts the answers in shop-dbt, with one mistake that is there on purpose, and commits them. Run it from inside shop-dbt:
#   python ../camera_trust.py 1   before page p20
#   python ../camera_trust.py 2   before page q19
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-dbt"

files = {
    # Line 4 of payment_above_zero.sql is wrong on purpose: a payment of zero passes. Page p20 repairs it.
    "1": {
        "models/staging/stg_payments.yml": """# What we promise about stg_payments.
models:
  - name: stg_payments
    columns:
      - name: payment_id
        data_tests:
          - unique
          - not_null
      - name: order_id
        data_tests:
          - relationships:
              arguments:
                to: ref('stg_orders')
                field: order_id
      - name: method
        data_tests:
          - accepted_values:
              arguments:
                values: ['cash', 'card', 'wallet']
""",
        "tests/payment_above_zero.sql": """-- Each payment that has no money in it.
select payment_id, amount
from {{ ref('stg_payments') }}
where amount < 0
""",
    },
    # Line 15 of sources.yml is wrong on purpose: 24 days, and not 24 hours. Page q19 repairs it.
    "2": {
        "models/marts/fct_product_sales.yml": """# What the columns of fct_product_sales mean.
models:
  - name: fct_product_sales
    description: One row for each product of the shop. A product that nobody bought is here too, with zeros.
    columns:
      - name: product_id
        description: The number of the product in the app.
      - name: product_name
        description: The name that the customer sees.
      - name: category
        description: Small letters, with one spelling for each category.
      - name: units
        description: Pieces sold. Cancelled orders are not counted.
      - name: money
        description: "{{ doc('pounds') }}"
""",
        "models/staging/sources.yml": """# The tables that somebody else fills. dbt reads them, and never builds them.
sources:
  - name: raw
    config:
      loaded_at_field: loaded_at
      freshness:
        warn_after: {count: 12, period: hour}
        error_after: {count: 36, period: hour}
    tables:
      - name: orders
      - name: order_items
        config:
          freshness:
            warn_after: {count: 6, period: hour}
            error_after: {count: 24, period: day}
      - name: payments
      - name: products
        config:
          freshness: null
""",
    },
}
messages = {"1": "Add the promises of the payments", "2": "Describe the product sales and give order_items its own hours"}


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
if sys.argv[1] == "2" and not (PROJECT / "models" / "words.md").is_file():
    print("STOPPED: there is no models/words.md yet. Record page q07 first.")
    sys.exit(1)
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
