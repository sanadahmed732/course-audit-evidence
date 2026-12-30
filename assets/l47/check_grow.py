# Checks the incremental model and the snapshot of lecture forty-seven. Run it from inside shop-dbt, with .venv on:
#   python ../check_grow.py 1
#   python ../check_grow.py 2
# It copies your project to a new folder with rows of its own, runs dbt there night after night, and removes the folder at the end.
# It never changes your files or your warehouse.duckdb. Screen output is ASCII only.
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

PAY_COLUMNS = ["payment_id", "order_id", "method", "amount", "paid_day", "loaded_at"]

PRICE_COLUMNS = ["product_id", "product_name", "list_price"]
not_ready = []


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        print("         " + str(line).encode("ascii", "backslashreplace").decode()[:140], flush=True)
    if problems:
        not_ready.append(name)


def run_dbt(place, *words):
    """Run one dbt command. It gives back the lines that say what is wrong, or nothing."""
    done = subprocess.run([sys.executable, "-c", "from dbt.cli.main import cli; cli()", *words], cwd=place, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode == 0:

        return []
    said = [re.sub(r"^\d\d:\d\d:\d\d\s*", "", line).strip() for line in (done.stdout + done.stderr).splitlines()]
    wanted = [line for line in said if line and "Encountered" not in line and "partial parsing" not in line and "Completed with" not in line and not line.startswith(("File ", "Done.", "compiled code"))
              and re.search(r"rror|not found|not valid|line \d+|required|must ", line) and not re.match(r"\d+ of \d+", line)]
    return ["dbt stopped :"] + (list(dict.fromkeys(wanted))[:4] or said[-3:])


def ask(place, question):
    with duckdb.connect(str(place / "warehouse.duckdb"), read_only=True) as shop:
        return shop.execute(question).fetchall()


def change(place, *lines):
    with duckdb.connect(str(place / "warehouse.duckdb")) as shop:
        for line in lines:
            shop.execute(line)



def raw_tables(place):
    """The raw tables of the checker, still empty."""
    (place / "warehouse.duckdb").unlink(missing_ok=True)
    change(place, "CREATE SCHEMA raw",
           "CREATE TABLE raw.orders (id INTEGER, cust INTEGER, status VARCHAR, order_ts TIMESTAMP, loaded_at TIMESTAMP)",
           "CREATE TABLE raw.order_items (order_no INTEGER, prod INTEGER, qty INTEGER, unit_price_piasters INTEGER, loaded_at TIMESTAMP)",
           "CREATE TABLE raw.payments (id INTEGER, order_no INTEGER, method VARCHAR, amount_piasters INTEGER, paid_ts TIMESTAMP, loaded_at TIMESTAMP)",
           "CREATE TABLE raw.products (id INTEGER, title VARCHAR, cat VARCHAR, list_price_piasters INTEGER, loaded_at TIMESTAMP)",
           "CREATE TABLE raw.customers (id INTEGER, name VARCHAR, area VARCHAR, changed_at TIMESTAMP, loaded_at TIMESTAMP)")


def nodes_of(place):
    return json.loads((place / "target" / "manifest.json").read_text(encoding="utf-8"))["nodes"]



def columns_of(place, schema, table):
    return [row[0] for row in ask(place, f"SELECT column_name FROM duckdb_columns() WHERE schema_name = '{schema}' AND table_name = '{table}' ORDER BY column_index")]


def payments(place):
    """Part one: two nights and one empty run, and what fct_payments says after each."""
    if not Path("models/marts/fct_payments.sql").is_file():
        return ["There is no models/marts/fct_payments.sql"]
    raw_tables(place)
    change(place, "INSERT INTO raw.payments VALUES (1, 1, 'cash', 5000, '2026-11-19 12:00:00', '2026-11-20 02:00:00'), (2, 2, 'card', 7550, '2026-12-09 12:00:00', '2026-12-10 02:00:00')")
    problem = run_dbt(place, "run", "-s", "stg_payments", "fct_payments")
    if problem:
        return problem
    kind = nodes_of(place)["model.shop_dbt.fct_payments"]["config"]["materialized"]
    if kind != "incremental":

        return [f"It is a {kind}, so each night builds all of it again"]
    if sorted(columns_of(place, "shop", "fct_payments")) != sorted(PAY_COLUMNS):
        return ["Expected : " + ", ".join(PAY_COLUMNS), "Yours    : " + ", ".join(columns_of(place, "shop", "fct_payments"))]
    if len(ask(place, "SELECT 1 FROM shop.fct_payments")) != 2:
        return ["The first run", "Expected : 2 rows", f"Yours    : {len(ask(place, 'SELECT 1 FROM shop.fct_payments'))}"]
    # Payment 1 changes with no new loaded_at. Only a model that reads the old nights again can see that. Payment 3 has the order of payment 1.
    change(place, "INSERT INTO raw.payments VALUES (3, 1, 'wallet', 900, '2026-12-10 12:00:00', '2026-12-11 02:00:00'), (4, 4, 'cash', 1200, '2026-12-05 12:00:00', '2026-12-11 02:00:00')",
           "UPDATE raw.payments SET amount_piasters = 8000, loaded_at = '2026-12-11 02:00:00' WHERE id = 2", "UPDATE raw.payments SET amount_piasters = 100 WHERE id = 1")
    for turn in ("", ", after a run with nothing new"):
        problem = run_dbt(place, "run", "-s", "fct_payments")
        if problem:
            return problem
        got = {}
        for number, amount in ask(place, "SELECT payment_id, amount FROM shop.fct_payments ORDER BY loaded_at"):
            got.setdefault(number, []).append(f"{amount:.2f}")
        for number, story, want in ((3, "Payment 3: new", "9.00"), (4, "Payment 4: paid on 2026-12-05, arrived on 2026-12-11", "12.00"),

                                    (2, "Payment 2: came back with another amount", "80.00")):
            if got.get(number) != [want]:
                return [story + turn, f"Expected : {want}", "Yours    : " + (" and ".join(got.get(number, [])) or "not here")]
        if 1 not in got:
            return ["Payment 1 is gone" + turn, "Payment 3 is for the same order. One order can have two payments"]
        if got[1] != ["50.00"]:
            return ["A payment of an old night was read again" + turn, "Expected : only what arrived after the last night"]
    return []


def promises(place):
    """Part one: the two tests of payment_id."""
    if not Path("models/marts/fct_payments.yml").is_file():
        return ["There is no models/marts/fct_payments.yml"]
    problem = run_dbt(place, "parse")
    if problem:

        return problem
    found = {}
    for node in nodes_of(place).values():
        if node["resource_type"] == "test" and node.get("attached_node") == "model.shop_dbt.fct_payments" and node.get("column_name") == "payment_id":
            found[node["test_metadata"]["name"]] = node["config"]["severity"].lower()
    problems = [f"There is no test {test} on payment_id" for test in ("unique", "not_null") if test not in found]
    return problems + [f"{test} only warns. Here it has to stop the work" for test in ("unique", "not_null") if found.get(test) == "warn"]


def prices(place):
    """Part two: one snapshot, some changes in the source, and one more snapshot."""
    if not list(Path("snapshots").glob("products_history.*")):
        return ["There is no snapshots/products_history.yml"], ["Not checked, because it reads products_history"]
    raw_tables(place)
    change(place, "INSERT INTO raw.products VALUES (1, 'Dates 1 kg', 'Food', 2500, '2026-12-10 02:00:00'), (2, 'Figs 1 kg', 'Food', 4000, '2026-12-10 02:00:00'), "
                  "(3, 'Soap', 'Home', 900, '2026-12-10 02:00:00'), (4, 'Nuts 1 kg', 'Food', 6000, '2026-12-10 02:00:00')")

    later = ["Not checked, because products_history is not ready"]
    problem = run_dbt(place, "snapshot", "-s", "products_history")
    if problem:
        return problem, later
    if not columns_of(place, "shop_history", "products_history"):
        return ["dbt snapshot made no table products_history in the schema history"], later
    # The whole file arrives again, so loaded_at is new on each row. That alone is not a change of the product.
    change(place, "UPDATE raw.products SET loaded_at = '2026-12-11 02:00:00'", "UPDATE raw.products SET list_price_piasters = 2700 WHERE id = 1",
           "UPDATE raw.products SET cat = 'Snacks' WHERE id = 2", "UPDATE raw.products SET title = 'Soap bar' WHERE id = 3")
    problem = run_dbt(place, "snapshot", "-s", "products_history")
    if problem:
        return problem, later
    rows = dict(ask(place, "SELECT id, count(*) FROM shop_history.products_history GROUP BY id"))
    history = []
    for number, story, want in ((1, "Product 1 has a new price", 2), (2, "Product 2 has a new category", 2), (3, "Product 3 has a new title, and nothing else", 1), (4, "Product 4 did not change", 1)):
        if rows.get(number, 0) != want:

            history = [story, f"Expected : {want} rows" if want > 1 else "Expected : 1 row", f"Yours    : {rows.get(number, 0)}"]
            break
    if not Path("models/marts/prices_now.sql").is_file():
        return history, ["There is no models/marts/prices_now.sql"]
    problem = run_dbt(place, "run", "-s", "prices_now")
    if problem:
        return history, problem
    parents = nodes_of(place)["model.shop_dbt.prices_now"]["depends_on"]["nodes"]
    if "snapshot.shop_dbt.products_history" not in parents:
        return history, ["It does not read products_history with ref"]
    if sorted(columns_of(place, "shop", "prices_now")) != sorted(PRICE_COLUMNS):
        return history, ["Expected : " + ", ".join(PRICE_COLUMNS), "Yours    : " + ", ".join(columns_of(place, "shop", "prices_now"))]
    # The price of today is the newest row of each product in the history that is there, right or wrong.
    today = ask(place, "SELECT id, arg_max(list_price_piasters, dbt_valid_from) / 100.0 FROM shop_history.products_history GROUP BY id ORDER BY id")
    got = {}
    for number, price in ask(place, "SELECT product_id, list_price FROM shop.prices_now ORDER BY list_price"):

        got.setdefault(number, []).append(f"{price:.2f}")
    for number, want in ((number, f"{price:.2f}") for number, price in today):
        if got.get(number) != [want]:
            return history, [f"Product {number}, after the new prices", f"Expected : {want}", "Yours    : " + (" and ".join(got.get(number, [])) or "not here")]
    return history, []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    names = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(names[:6])] if names else []


reader = argparse.ArgumentParser(prog="check_grow.py", description="Check the incremental model and the snapshot of lecture forty-seven")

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

root = Path(tempfile.mkdtemp(prefix="check_grow_"))
try:
    place = root / "shop-dbt"

    shutil.copytree(".", place, ignore=shutil.ignore_patterns(".venv", ".git", "target", "logs", "later", "*.duckdb", "*.wal", "__pycache__"))
    if part == 1:
        show("fct_payments.sql", payments(place))
        show("fct_payments.yml", promises(place))
    else:
        history, now = prices(place)
        show("products_history.yml", history)
        show("prices_now.sql", now)
finally:
    shutil.rmtree(root, ignore_errors=True)
show("Git", saved())
if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")
