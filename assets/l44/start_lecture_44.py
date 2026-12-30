"""Lecture 44 start script. Run it ONCE, OFF CAMERA, before page p01.

    python start_lecture_44.py

Run it in /c/de-course. It creates the source tree of the lecture in the folder
lecture-44: code only. The data files are made on camera by make_data.py.

Roadmap row: Lesson 44 - Warehouse Fundamentals, DuckDB & Serving Layer;
phase: Storage, Lakehouse & Analytics Engineering.
Course target: Python 3.14.11 with DuckDB 2.0.1. The lecture is a local DuckDB
workflow. NOT TESTED: Windows, any cloud warehouse, any cluster, Spark, Kafka,
Flink, or any other nonlocal service.

It refuses to touch an existing folder. --reset deletes the whole folder and
starts again from page p01. ASCII output only.
"""
import argparse
import platform
import shutil
import sys
from pathlib import Path

FOLDER = "lecture-44"
TARGET = "3.14.11"
FILES = {}

FILES['.vscode/settings.json'] = r'''{
  "editor.quickSuggestions": {"other": "off", "comments": "off", "strings": "off"},
  "editor.suggestOnTriggerCharacters": false,
  "editor.acceptSuggestionOnEnter": "off",
  "editor.parameterHints.enabled": false,
  "editor.inlineSuggest.enabled": false,
  "editor.autoClosingBrackets": "never",
  "editor.autoClosingQuotes": "never",
  "editor.formatOnSave": false,
  "files.autoSave": "off"
}
'''

FILES['build_serving.py'] = r'''"""Run the six steps of part two on warehouse.duckdb: python build_serving.py

Run it after build_warehouse.py. A second run gives the same answers.
"""
import serving as s
import warehouse as w


def main():
    con = w.open_warehouse(w.DB)
    print(f"batch rows staged: {s.stage_batch(con, 'data/sales_batch2.csv')}")
    print(f"clean rows after dedupe: {s.dedupe_stage(con)}")
    print(f"fact rows after upsert: {s.upsert_fact(con)}")
    print(f"quality: {s.quality_report(con)}")
    print(f"serving rows: {s.build_serving(con)}")
    print(f"rerun safe: {s.rerun_is_safe(con)}")
    con.close()


if __name__ == "__main__":
    main()
'''

FILES['build_warehouse.py'] = r'''"""Run the six steps of part one, in order, on warehouse.duckdb.

    python build_warehouse.py

It starts again each time: the tables are created again, so a second run
gives the same answers.
"""
import warehouse as w


def main():
    con = w.open_warehouse(w.DB)
    print(f"step 1 open: {w.DB}")
    print(f"step 2 raw_sales rows: {w.load_raw(con)}")
    print(f"step 3 dim_customer rows: {w.build_dim_customer(con)}")
    print(f"step 4 fact_sales rows: {w.build_fact_sales(con)}")
    print(f"step 5 reconcile raw = fact: {w.reconcile(con)}")
    print(f"step 6 rollback keeps dim_customer rows: {w.rollback_demo(con)}")
    con.close()
    print(f"build finished: {w.DB} written")


if __name__ == "__main__":
    main()
'''

FILES['inspect_warehouse.py'] = r'''"""Count the rows of each table in warehouse.duckdb: python inspect_warehouse.py"""
import duckdb
import warehouse as w


def main():
    print(f"duckdb {duckdb.__version__}")
    con = duckdb.connect(w.DB, read_only=True)
    for name in ["raw_sales", "dim_customer", "fact_sales"]:
        count = con.execute(f"SELECT COUNT(*) FROM {name}").fetchall()[0][0]
        print(f"{name} rows: {count}")
    con.close()


if __name__ == "__main__":
    main()
'''

FILES['make_data.py'] = r'''"""Write the synthetic data of lecture 44. Standard library only.

    python make_data.py

Nothing here is real. The data is random with a fixed seed, so every run
gives the same files.
"""
import csv
import os
import random
from datetime import date, timedelta

rng = random.Random(44)
REGIONS = ["North", "South", "East", "West", "Centre"]
PRICES = {"P1": 1200, "P2": 2500, "P3": 800, "P4": 4300,
          "P5": 990, "P6": 1750, "P7": 3100, "P8": 640}
START = date(2026, 1, 1)
HEADER = ["order_line_id", "order_date", "customer_id", "product", "qty",
          "unit_cents", "amount_cents"]


def write(path, header, rows):
    os.makedirs("data", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    print(f"Wrote {path}: {len(rows)} rows")


def line(number, customers):
    product = rng.choice(list(PRICES))
    qty = rng.randint(1, 5)
    unit = PRICES[product]
    day = START + timedelta(days=rng.randrange(90))
    return [f"L{number:06}", day.isoformat(), rng.choice(customers),
            product, qty, unit, qty * unit]


def main():
    customers = [[f"C{n:03}", rng.choice(REGIONS),
                  rng.choice(["Retail", "Wholesale"])]
                 for n in range(1, 201)]
    ids = [row[0] for row in customers]
    write("data/customers.csv", ["customer_id", "region", "segment"], customers)
    sales = [line(n, ids) for n in range(1, 6001)]
    write("data/sales.csv", HEADER, sales)
    new = [line(n, ids) for n in range(6001, 7501)]
    again = [list(row) for row in rng.sample(sales, 30)]
    repeat = [list(row) for row in rng.sample(new, 20)]
    batch = new + again + repeat
    rng.shuffle(batch)
    write("data/sales_batch2.csv", HEADER, batch)


if __name__ == "__main__":
    main()
'''

FILES['query.py'] = r'''"""Read the serving view: python query.py"""
import duckdb
import warehouse as w

SQL = """
SELECT region, month, revenue_cents, lines
FROM serving_region_month
ORDER BY region, month
"""


def main():
    con = duckdb.connect(w.DB, read_only=True)
    rows = con.execute(SQL).fetchall()
    print("region month revenue_cents lines")
    for region, month, revenue, lines in rows:
        print(f"{region} {month} {revenue} {lines}")
    print(f"serving rows: {len(rows)}")
    con.close()


if __name__ == "__main__":
    main()
'''

FILES['rank.py'] = r'''"""Top customer by revenue in each region, with QUALIFY: python rank.py"""
import duckdb
import warehouse as w

SQL = """
SELECT region, customer_id, SUM(amount_cents) AS revenue_cents
FROM fact_sales
GROUP BY region, customer_id
QUALIFY row_number() OVER (PARTITION BY region
                           ORDER BY SUM(amount_cents) DESC) = 1
ORDER BY region
"""


def main():
    con = duckdb.connect(w.DB, read_only=True)
    print("region customer revenue_cents")
    for region, customer, revenue in con.execute(SQL).fetchall():
        print(f"{region} {customer} {revenue}")
    con.close()


if __name__ == "__main__":
    main()
'''

FILES['serving.py'] = r'''"""Part two: six steps that stage, merge and serve the warehouse data."""


def stage_batch(con, path):
    """Step 1. Read a new batch of sales into the staging table stg_sales."""
    # a SQL text that reads the batch file, then run it
    return None


def dedupe_stage(con):
    """Step 2. Keep one row per order_line_id in stg_clean. Return the count."""
    # a SQL text with QUALIFY that keeps the first row of each key
    return None


def upsert_fact(con):
    """Step 3. Replace the matching lines in fact_sales inside one transaction."""
    # open a transaction, delete the old lines, insert the new ones
    return None


def quality_report(con):
    """Step 4. Return the row count and the duplicate keys of fact_sales."""
    # count the rows, then count the keys that appear more than once
    return None


def build_serving(con):
    """Step 5. Build the serving table and its view. Return the view row count."""
    # a SQL text that aggregates fact_sales by region and month
    return None


def rerun_is_safe(con):
    """Step 6. Running the merge twice gives the same count. Return True or False."""
    # run upsert_fact twice and compare the two answers
    return None
'''

FILES['warehouse.py'] = r'''"""Part one: six steps that build a small warehouse in DuckDB."""
import duckdb

DB = "warehouse.duckdb"


def open_warehouse(path=DB):
    """Step 1. Open a DuckDB database file. It is created if it is missing."""
    # open the file with duckdb.connect, one connection for the lesson
    return None


def load_raw(con):
    """Step 2. Read data/sales.csv into the table raw_sales. Return the row count."""
    # a SQL text that creates raw_sales from the CSV, then run it
    return None


def build_dim_customer(con):
    """Step 3. Build dim_customer. customer_id is the primary key."""
    # a SQL text for the table with a PRIMARY KEY, then load the CSV
    return None


def build_fact_sales(con):
    """Step 4. Build fact_sales: one row per order line, with the region."""
    # a SQL text that joins raw_sales with dim_customer, then run it
    return None


def reconcile(con):
    """Step 5. Return True when the amount in fact_sales equals raw_sales."""
    # read the two SUM values with two queries
    return None


def rollback_demo(con):
    """Step 6. A change inside a transaction can be rolled back. Return the count."""
    # open a transaction, insert one row, roll the change back
    return None
'''

FILES['needs.txt'] = "duckdb==2.0.1\n"


def write_tree(folder):
    """Write a clean source tree. The folder must not exist yet."""
    folder.mkdir(parents=True)
    for name, text in FILES.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    return folder


def main():
    parser = argparse.ArgumentParser(description="Prepare lecture 44")
    parser.add_argument("--root", default=".",
                        help="folder that holds lecture-44")
    parser.add_argument("--reset", action="store_true",
                        help="delete the project and start again from p01")
    options = parser.parse_args()
    version = platform.python_version()
    print(f"Python {version}" + ("" if version == TARGET else
          f": NOTE, the course target is Python {TARGET}"))
    folder = Path(options.root) / FOLDER
    if folder.exists():
        if not options.reset:
            print(f"{FOLDER} exists already. Continue working in it.")
            print("To delete it and start again from p01, add --reset.")
            return 1
        shutil.rmtree(folder)
    write_tree(folder)
    print(f"Wrote a clean source tree: {len(FILES)} files")
    print(f"Ready: cd {FOLDER}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
