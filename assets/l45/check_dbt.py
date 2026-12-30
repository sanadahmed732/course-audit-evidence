# Checks the models of lecture forty-five. Run it from inside shop-dbt, with .venv on:
#   python ../check_dbt.py 1
#   python ../check_dbt.py 2
# It copies your project to a new folder with rows of its own, runs dbt there, and removes the folder at the end.
# It never changes your files or your warehouse.duckdb. Screen output is ASCII only.
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from decimal import Decimal
from pathlib import Path

PRODUCTS = [(11, "Dates 1 kg", " Food", 9050), (12, "Milk 1 L", "DRINKS", 4225), (13, "Broom", "home", 7500),
            (14, "Jam 300 g", "food", 5999), (15, "Lamp", "Home ", 12000)]
ORDERS = [(1, 5, "paid"), (2, 6, " PAID"), (3, 5, "Cancelled "), (4, 7, "Paid"), (5, 8, "CANCELLED")]
ITEMS = [(1, 11, 2, 9050), (1, 12, 1, 4225), (2, 11, 1, 9000), (3, 13, 4, 7500), (4, 14, 3, 5999), (5, 12, 9, 4225)]
not_ready = []


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        print("         " + str(line).encode("ascii", "backslashreplace").decode()[:140], flush=True)
    if problems:
        not_ready.append(name)


def warehouse(place):
    """The raw tables of the checker, with rows that nobody has seen."""
    with duckdb.connect(str(place / "warehouse.duckdb")) as shop:
        shop.execute("CREATE SCHEMA raw")
        shop.execute("CREATE TABLE raw.orders (id INTEGER, cust INTEGER, status VARCHAR, order_ts TIMESTAMP)")
        shop.execute("CREATE TABLE raw.order_items (order_no INTEGER, prod INTEGER, qty INTEGER, unit_price_piasters INTEGER)")
        shop.execute("CREATE TABLE raw.payments (id INTEGER, order_no INTEGER, method VARCHAR, amount_piasters INTEGER, paid_ts TIMESTAMP)")
        shop.execute("CREATE TABLE raw.products (id INTEGER, title VARCHAR, cat VARCHAR, list_price_piasters INTEGER)")
        shop.executemany("INSERT INTO raw.orders VALUES (?, ?, ?, ?)", [(*order, datetime(2026, 12, 20, 10)) for order in ORDERS])
        shop.executemany("INSERT INTO raw.order_items VALUES (?, ?, ?, ?)", ITEMS)
        shop.executemany("INSERT INTO raw.products VALUES (?, ?, ?, ?)", PRODUCTS)


def build(place, model):
    """Run dbt for one model and all that it needs. It gives back the problem, or nothing."""
    done = subprocess.run([sys.executable, "-c", "from dbt.cli.main import cli; cli()", "run", "-s", f"+{model}"],
                          cwd=place, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode == 0:
        return []
    said = [re.sub(r"^\d\d:\d\d:\d\d\s*", "", line).strip() for line in (done.stdout + done.stderr).splitlines()]
    wanted = [line for line in said if re.search(r"Error|depends on a node|does not exist|not found", line) and "Encountered" not in line and "partial parsing" not in line]
    return ["dbt run stopped :"] + list(dict.fromkeys(wanted))[:3]


def typed_names(path):
    """The tables that this file reads by a typed name, and not with source or ref."""
    text = re.sub(r"--[^\n]*|/\*.*?\*/|\{#.*?#\}", " ", path.read_text(encoding="utf-8", errors="replace"), flags=re.S)
    return re.findall(r'\b(?:from|join)\s+((?:"?\w+"?\.)+"?\w+"?)', re.sub(r"\{\{.*?\}\}", " jinja ", text, flags=re.S), flags=re.I)


def model(place, folder, name, columns, rows, only, table=False):
    path = Path("models") / folder / f"{name}.sql"
    if not path.is_file():
        other = [str(found.as_posix()) for found in Path("models").rglob(f"{name}.sql")]
        return [f"It is in {other[0]}. Its place is {path.as_posix()}"] if other else [f"There is no {path.as_posix()}"]
    typed = typed_names(path)
    if typed:
        return [f"It reads {typed[0]} by a typed name. Use {'source' if 'raw' in typed[0].lower() else 'ref'}"]
    problem = build(place, name)
    if problem:
        return problem
    node = json.loads((place / "target" / "manifest.json").read_text(encoding="utf-8"))["nodes"][f"model.shop_dbt.{name}"]
    reads = node["depends_on"]["nodes"]
    if only == "source" and "source.shop_dbt.raw.products" not in reads:
        return ["It does not read the source raw, products"]
    if only != "source" and any(one.startswith("source.") for one in reads):
        return ["It reads a source. Only the staging models do that"]
    if only not in ("source", "") and f"model.shop_dbt.{only}" not in reads:
        return [f"It does not read {only}"]
    if table and node["config"]["materialized"] != "table":
        return [f"It is built as a {node['config']['materialized']}. The task asks for a table"]
    with duckdb.connect(str(place / "warehouse.duckdb"), read_only=True) as shop:
        found = shop.execute(f"SELECT * FROM shop.{name}")
        names = [column[0] for column in found.description]
        got = found.fetchall()
    if names != columns:
        return ["Expected columns : " + ", ".join(columns), "Yours            : " + ", ".join(names)]
    tidy = lambda row: tuple(Decimal(str(value)).quantize(Decimal("0.01")) if isinstance(value, (int, float, Decimal)) else value for value in row)
    want, got = {row[0]: tidy(row) for row in rows}, [tidy(row) for row in got]
    keys = [int(row[0]) if isinstance(row[0], Decimal) else row[0] for row in got]
    if len(keys) != len(set(keys)):
        return [f"There is more than one row for the same {columns[0]}"]
    missing = [row for row in rows if row[0] not in keys]
    if missing:
        return [f"Expected : {len(rows)} rows", f"Yours    : {len(got)} rows. Missing : " + ", ".join(str(row[1] if len(row) > 2 else row[0]) for row in missing)]
    extra = [key for key in keys if key not in want]
    if extra:
        return [f"There is a row that should not be there : {extra[0]!r}"]
    for key, row in zip(keys, got):
        if row != want[key]:
            place_ = next(number for number, pair in enumerate(zip(row, want[key])) if pair[0] != pair[1])
            plain = lambda value: "empty" if value is None else int(value) if columns[place_] in ("units", "products") and value == int(value) else value
            return [f"Row      : {columns[0]} {key}", f"Expected : {columns[place_]} {plain(want[key][place_])}", f"Yours    : {columns[place_]} {plain(row[place_])}"]
    return []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    names = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(names[:6])] if names else []


reader = argparse.ArgumentParser(prog="check_dbt.py", description="Check the models of lecture forty-five")
reader.add_argument("part", type=int, choices=(1, 2), help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("dbt_project.yml").exists():
    print("NOT READY: this is not shop-dbt. Check pwd.")
    sys.exit(1)
try:
    import dbt.cli.main  # noqa: F401
    import duckdb
except ImportError as error:
    print(f"NOT READY: this Python has no {error.name}. Type source .venv/Scripts/activate, then ask again.")
    sys.exit(1)

tidy_category = {number: category.strip().lower() for number, _, category, _ in PRODUCTS}
price = lambda piasters: Decimal(piasters) / 100
root = Path(tempfile.mkdtemp(prefix="check_dbt_"))
try:
    place = root / "shop-dbt"
    shutil.copytree(".", place, ignore=shutil.ignore_patterns(".venv", ".git", "target", "logs", "later", "*.duckdb", "*.wal", "__pycache__"))
    warehouse(place)
    if part == 1:
        show("stg_products.sql", model(place, "staging", "stg_products", ["product_id", "product_name", "category", "list_price"],
             [(number, name, tidy_category[number], price(cost)) for number, name, _, cost in PRODUCTS], "source"))
        counts = {}
        for category in tidy_category.values():
            counts[category] = counts.get(category, 0) + 1
        folder = "" if Path("models/category_products.sql").exists() or not Path("models/marts/category_products.sql").exists() else "marts"
        show("category_products.sql", model(place, folder, "category_products", ["category", "products"], list(counts.items()), "stg_products"))
    else:
        cancelled = {number for number, _, status in ORDERS if status.strip().lower() == "cancelled"}
        rows = []
        for number, name, _, _ in PRODUCTS:
            sold = [(quantity, cost) for order, product, quantity, cost in ITEMS if product == number and order not in cancelled]
            rows.append((number, name, tidy_category[number], sum(quantity for quantity, _ in sold), sum((quantity * price(cost) for quantity, cost in sold), Decimal(0))))
        show("fct_product_sales.sql", model(place, "marts", "fct_product_sales", ["product_id", "product_name", "category", "units", "money"], rows, "", table=True))
finally:
    shutil.rmtree(root, ignore_errors=True)
show("Git", saved())
if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")
