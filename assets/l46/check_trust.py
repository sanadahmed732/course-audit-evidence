# Checks the tests, the docs and the freshness of lecture forty-six. Run it from inside shop-dbt, with .venv on:
#   python ../check_trust.py 1
#   python ../check_trust.py 2
# It copies your project to a new folder with rows of its own, runs dbt there, and removes the folder at the end.
# It never changes your files or your warehouse.duckdb. Screen output is ASCII only.
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ORDERS = [(1, 5, "paid"), (2, 6, "Paid"), (3, 7, "paid"), (4, 8, "cancelled")]
GOOD = [(1, 1, "cash", 5000), (2, 2, "card", 7550), (3, 3, "wallet", 1)]
# Each of these rows breaks one promise: a repeated number, no number, no such order, another method, zero, and below zero.
BAD = [(1, 1, "cash", 5000), (1, 1, "cash", 900), (None, 2, "card", 900), (5, 99, "cash", 900), (6, 2, "cheque", 900), (7, 3, "cash", 0), (8, 3, "cash", -500)]
PROMISES = [("payment_id", "unique"), ("payment_id", "not_null"), ("order_id", "relationships"), ("method", "accepted_values")]
COLUMNS = ["product_id", "product_name", "category", "units", "money"]
not_ready = []


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        print("         " + str(line).encode("ascii", "backslashreplace").decode()[:140], flush=True)
    if problems:
        not_ready.append(name)


def warehouse(place, payments):
    """The raw tables of the checker, with rows that nobody has seen."""
    (place / "warehouse.duckdb").unlink(missing_ok=True)
    with duckdb.connect(str(place / "warehouse.duckdb")) as shop:
        shop.execute("CREATE SCHEMA raw")
        shop.execute("CREATE TABLE raw.orders (id INTEGER, cust INTEGER, status VARCHAR, order_ts TIMESTAMP, loaded_at TIMESTAMP)")
        shop.execute("CREATE TABLE raw.order_items (order_no INTEGER, prod INTEGER, qty INTEGER, unit_price_piasters INTEGER, loaded_at TIMESTAMP)")
        shop.execute("CREATE TABLE raw.payments (id INTEGER, order_no INTEGER, method VARCHAR, amount_piasters INTEGER, paid_ts TIMESTAMP, loaded_at TIMESTAMP)")
        shop.execute("CREATE TABLE raw.products (id INTEGER, title VARCHAR, cat VARCHAR, list_price_piasters INTEGER, loaded_at TIMESTAMP)")
        day = datetime(2026, 12, 20, 10)
        shop.executemany("INSERT INTO raw.orders VALUES (?, ?, ?, ?, ?)", [(*order, day, day) for order in ORDERS])
        shop.execute("INSERT INTO raw.order_items VALUES (1, 11, 2, 2500, ?)", [day])
        shop.executemany("INSERT INTO raw.payments VALUES (?, ?, ?, ?, ?, ?)", [(*payment, day, day) for payment in payments])
        shop.execute("INSERT INTO raw.products VALUES (11, 'Dates 1 kg', 'Food', 2500, ?)", [day])


def run_dbt(place, *words):
    """Run one dbt command. It gives back the lines that say what is wrong with a file, or nothing."""
    done = subprocess.run([sys.executable, "-c", "from dbt.cli.main import cli; cli()", *words], cwd=place, capture_output=True, encoding="utf-8", errors="replace")
    said = [re.sub(r"^\d\d:\d\d:\d\d\s*", "", line).strip() for line in (done.stdout + done.stderr).splitlines()]
    # A test that fails and a table that is late also end with 1, and they are not broken files.
    broken = words[0] in ("run", "parse") or any(re.match(r"(Compilation|Parsing|Runtime|Validation) Error", line) for line in said)
    if done.returncode == 0 or not broken:
        return []
    wanted = [line for line in said if line and "Encountered" not in line and "partial parsing" not in line and not line.startswith("File ")
              and re.search(r"rror|not found|not valid|line \d+|\.yml|\.sql|\.md", line)]
    return ["dbt stopped :"] + list(dict.fromkeys(wanted))[:4]


def read(place, name):
    return json.loads((place / "target" / name).read_text(encoding="utf-8"))


def promises(place):
    """Part one: the four tests of stg_payments, and the test of your own, on good rows and on bad ones."""
    here = [name for name in ("models/staging/stg_payments.yml", "tests/payment_above_zero.sql") if not Path(name).is_file()]
    results = {}
    for kind, payments in (("good", GOOD), ("bad", BAD)):
        warehouse(place, payments)
        problem = run_dbt(place, "run", "-s", "stg_orders", "stg_payments") or run_dbt(place, "test", "-s", "stg_payments")
        if problem:
            show("stg_payments.yml", problem)
            show("payment_above_zero.sql", ["Not checked, because dbt stopped"])
            return
        results[kind] = {one["unique_id"]: one for one in read(place, "run_results.json")["results"]}
    nodes = read(place, "manifest.json")["nodes"]
    found = {}
    for key, node in nodes.items():
        if node["resource_type"] == "test" and node.get("attached_node") == "model.shop_dbt.stg_payments":
            found[node["column_name"], node["test_metadata"]["name"]] = key
    problems = [f"There is no {here[0]}"] if here and "yml" in here[0] else []
    for column, test in PROMISES if not problems else []:
        key = found.get((column, test))
        if not key:
            problems.append(f"There is no test {test} on {column}")
        elif key not in results["good"]:
            problems.append(f"{test} on {column} did not run. Is the name in ref right?")
        elif results["good"][key]["status"] != "pass":
            problems.append(f"{test} on {column} fails on good rows")
        elif results["bad"][key]["status"] == "warn":
            problems.append(f"{test} on {column} only warns. Here it has to stop the work")
        elif results["bad"][key]["status"] != "fail":
            problems.append(f"{test} on {column} did not see a bad row")
    show("stg_payments.yml", problems)
    own, problems = "test.shop_dbt.payment_above_zero", []
    if here and "sql" in here[-1]:
        problems = [f"There is no {here[-1]}"]
    elif own not in results["good"]:
        problems = ["It does not read stg_payments with ref"]
    elif results["good"][own]["status"] != "pass":
        problems = ["It fails on good rows. One of them is a payment of 0.01 pounds"]
    elif results["bad"][own]["status"] == "warn":
        problems = ["It only warns. Here it has to stop the work"]
    elif results["bad"][own]["failures"] != 2:
        problems = ["Expected : 2 rows, the payment of 0 pounds and the payment of -5", f"Yours    : {results['bad'][own]['failures']}"]
    show("payment_above_zero.sql", problems)


def words(place):
    """Part two, first half: what the docs say about fct_product_sales."""
    if not Path("models/marts/fct_product_sales.yml").is_file():
        return ["There is no models/marts/fct_product_sales.yml"]
    problem = run_dbt(place, "parse")
    if problem:
        return problem
    said = read(place, "manifest.json")["nodes"]["model.shop_dbt.fct_product_sales"]
    texts = {"the table": said["description"], **{column: said["columns"].get(column, {}).get("description", "") for column in COLUMNS}}
    problems = [f"{name} has no description" for name, text in texts.items() if not text.strip()]
    problems += [f"{name} says only: {text.strip()}. Say what it means, in four words or more" for name, text in texts.items() if text.strip() and len(text.split()) < 4]
    problems += [f"The table has no column {name}" for name in said["columns"] if name not in COLUMNS]
    if not problems and not re.search(r"pound|EGP", texts["money"], re.I):
        problems = ["money does not say its unit"]
    return problems


def hours(place):
    """Part two, second half: tables of another age, and what dbt source freshness says about them."""
    for age, others, expected in ((5, 11, ("pass", "pass", "pass")), (7, 13, ("warn", "warn", "warn")), (25, 35, ("error", "warn", "warn")), (25, 37, ("error", "error", "error"))):
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        with duckdb.connect(str(place / "warehouse.duckdb")) as shop:
            for table, old in (("order_items", age), ("orders", others), ("payments", others), ("products", 9000)):
                shop.execute(f"UPDATE raw.{table} SET loaded_at = ?", [now - timedelta(hours=old)])
        (place / "target" / "sources.json").unlink(missing_ok=True)
        problem = run_dbt(place, "source", "freshness")
        if problem or not (place / "target" / "sources.json").is_file():
            return problem or ["dbt source freshness wrote no answer"]
        got = {one["unique_id"].split(".")[-1]: one["status"] for one in read(place, "sources.json")["results"]}
        for table, old, want in zip(("order_items", "orders", "payments"), (age, others, others), expected):
            if got.get(table) != want:
                return [f"{table}, when its last row is {old} hours old", f"Expected : {want}", f"Yours    : {got.get(table, 'not asked')}"]
        if "products" in got:
            return ["products is asked too. The lecture took it out with freshness: null"]
    return []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    names = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(names[:6])] if names else []


reader = argparse.ArgumentParser(prog="check_trust.py", description="Check the tests, the docs and the freshness of lecture forty-six")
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

root = Path(tempfile.mkdtemp(prefix="check_trust_"))
try:
    place = root / "shop-dbt"
    shutil.copytree(".", place, ignore=shutil.ignore_patterns(".venv", ".git", "target", "logs", "later", "*.duckdb", "*.wal", "__pycache__"))
    if part == 1:
        promises(place)
    else:
        warehouse(place, GOOD)
        show("fct_product_sales.yml", words(place))
        show("sources.yml", hours(place))
finally:
    shutil.rmtree(root, ignore_errors=True)
show("Git", saved())
if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")
