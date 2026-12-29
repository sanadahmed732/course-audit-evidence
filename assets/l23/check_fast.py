# Checks the measurements of lecture twenty-three. Run it from inside shop-fast, after source ../../17/shop-db/pg.env:
#   python ../check_fast.py --part 1
#   python ../check_fast.py --part 2
# It connects to PostgreSQL with psql, as you do. It never touches the database shop: it makes a new database with the
# same rows, and removes it at the end. There it runs each query as it was given to you, then YOUR indexes.sql,
# and then YOUR query, and compares the rows, the plan and the time.
# Then it reads your files in before and after. A number in claims.csv has to be in them: a claim is not a measurement.
# Screen output is ASCII only.
import argparse
import csv
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

TRY = f"check_fast_{os.getpid()}"
# The rows of big.sql. The tables are UNLOGGED, only to be ready sooner: the plans are the same.
SHOP = """
SET client_min_messages = warning;
CREATE SCHEMA sales;
CREATE UNLOGGED TABLE sales.customers (customer_id integer PRIMARY KEY, name text NOT NULL, card text UNIQUE, joined_on date NOT NULL);
CREATE UNLOGGED TABLE sales.orders (order_id integer PRIMARY KEY, customer_id integer NOT NULL REFERENCES sales.customers,
    ordered_on date NOT NULL, amount numeric(10,2) NOT NULL CHECK (amount > 0), paid boolean NOT NULL DEFAULT false);
CREATE UNLOGGED TABLE sales.payments (payment_id integer PRIMARY KEY, order_id integer, paid_on date NOT NULL,
    amount numeric(10,2) NOT NULL CHECK (amount > 0));
CREATE UNLOGGED TABLE sales.lines (line_id integer PRIMARY KEY, order_id integer NOT NULL, product text NOT NULL, region text,
    amount numeric(10,2) NOT NULL CHECK (amount > 0));
INSERT INTO sales.customers (customer_id, name, card, joined_on) VALUES
    (1, 'Mona', '00017', '2026-11-02'), (2, 'Karim', '00023', '2026-11-15'), (3, 'Salma', NULL, '2026-12-01'),
    (4, 'Omar', '00031', '2026-12-03'), (5, 'nour', '00042', '2026-12-04'), (6, 'Hany ', NULL, '2026-12-06'),
    (7, 'Laila', '00058', '2026-12-10'), (8, 'Omar', '00064', '2026-12-14');
INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount, paid) VALUES
    (1, 1, '2026-12-01', 250.00, true), (2, 1, '2026-12-05', 99.50, false), (3, 2, '2026-12-07', 480.00, false),
    (4, 3, '2026-12-09', 75.00, true), (5, 4, '2026-12-09', 1250.00, true), (6, 2, '2026-12-11', 60.00, false),
    (7, 7, '2026-12-12', 480.00, true), (8, 1, '2026-12-14', 320.00, false), (9, 5, '2026-12-15', 99.50, true),
    (10, 4, '2026-12-16', 700.00, false), (11, 3, '2026-12-18', 45.00, true), (12, 2, '2026-11-28', 510.00, true);
INSERT INTO sales.payments (payment_id, order_id, paid_on, amount) VALUES
    (1, 12, '2026-11-29', 510.00), (2, 1, '2026-12-02', 250.00), (3, 4, '2026-12-09', 75.00),
    (4, 5, '2026-12-10', 625.00), (5, 5, '2026-12-10', 625.00), (6, 7, '2026-12-13', 480.00),
    (7, 9, '2026-12-15', 99.50), (8, 99, '2026-12-16', 60.00), (9, NULL, '2026-12-17', 320.00),
    (10, 10, '2026-12-17', 300.00);
INSERT INTO sales.lines (line_id, order_id, product, region, amount) VALUES
    (1, 1, 'Rice', 'Cairo', 150.00), (2, 1, 'Oil', 'Cairo', 100.00), (3, 2, 'Tea', 'Cairo', 99.50),
    (4, 3, 'Rice', 'Tanta', 300.00), (5, 3, 'Oil', 'Tanta', 180.00), (6, 4, 'Tea', 'Alex', 75.00),
    (7, 5, 'Rice', 'Alex', 900.00), (8, 5, 'Oil', 'Alex', 350.00), (9, 6, 'Tea', 'Tanta', 60.00),
    (10, 7, 'Rice', NULL, 480.00), (11, 8, 'Oil', 'Cairo', 320.00), (12, 9, 'Tea', NULL, 99.50),
    (13, 10, 'Rice', 'Alex', 450.00), (14, 10, 'Oil', 'Cairo', 250.00), (15, 11, 'Tea', 'Alex', 45.00),
    (16, 12, 'Rice', 'Tanta', 300.00), (17, 12, 'Tea', 'Tanta', 210.00);
INSERT INTO sales.customers (customer_id, name, card, joined_on)
SELECT n, 'Customer ' || n, 'N' || n, DATE '2024-01-01' + n % 700 FROM generate_series(9, 20000) AS n;
INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount, paid)
SELECT n, 9 + (n * 7919::bigint) % 19992, DATE '2024-01-01' + n / 460, 20 + (n * 104729::bigint) % 98000 / 100.0, n % 40 <> 0
FROM generate_series(1001, 500988) AS n;
INSERT INTO sales.lines (line_id, order_id, product, region, amount)
SELECT 2 * o.order_id + part, o.order_id, (ARRAY['Rice', 'Oil', 'Tea'])[1 + (o.order_id + part) % 3],
    (ARRAY['Cairo', 'Alex', 'Tanta'])[1 + o.order_id % 3], CASE part WHEN 0 THEN 10 ELSE o.amount - 10 END
FROM sales.orders AS o CROSS JOIN generate_series(0, 1) AS part WHERE o.order_id > 1000;
INSERT INTO sales.payments (payment_id, order_id, paid_on, amount)
SELECT order_id, order_id, ordered_on + order_id % 5, amount FROM sales.orders WHERE paid AND order_id > 1000;
ALTER TABLE sales.orders SET (parallel_workers = 0);
ALTER TABLE sales.lines SET (parallel_workers = 0);
ALTER TABLE sales.payments SET (parallel_workers = 0);
VACUUM (ANALYZE);
"""
# Orders go and rows come. After that, your query still has to give the same answer as the query you were given.
LATER = """
DELETE FROM sales.orders WHERE amount > 950;
INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount, paid) VALUES
    (900003, 777, '2027-01-05', 5000.00, true), (900001, 777, '2027-01-05', 5000.00, true), (900002, 5, '2027-01-06', 7000.00, true);
INSERT INTO sales.payments (payment_id, order_id, paid_on, amount) VALUES
    (900001, 900001, '2026-10-31', 1.00), (900002, 900001, '2026-11-01', 2.00), (900003, 900003, '2026-11-30', 3.00),
    (900004, 4242, '2026-12-01', 4.00), (900005, 4242, '2025-11-15', 5.00), (900006, 4242, '2026-12-13', 6.00),
    (900007, 4242, '2026-12-14', 7.00), (900008, 4242, '2026-12-20', 8.00), (900009, 4242, '2026-12-21', 9.00);
INSERT INTO sales.lines (line_id, order_id, product, region, amount) VALUES (2000000, 4242, 'Soap', NULL, 6.00);
"""
# The five queries, as start_fast.py gave them, and what has to be gone from the plan.
GIVEN = {
    "order": ("SELECT line_id, product, amount FROM sales.lines WHERE order_id = 4242", "Seq Scan", "order_id = 4242"),
    "week": ("SELECT payment_id, order_id, amount FROM sales.payments WHERE paid_on BETWEEN '2026-12-14' AND '2026-12-20'",
             "Seq Scan", "paid_on >= '2026-12-14'"),
    "month": ("SELECT payment_id, amount FROM sales.payments WHERE to_char(paid_on, 'YYYY-MM') = '2026-11'", "Seq Scan", "paid_on"),
    "top": ("SELECT order_id, amount FROM sales.orders ORDER BY amount DESC, order_id LIMIT 10", "Sort", "Limit"),
    "paid": ("SELECT o.order_id, o.ordered_on, p.paid_on FROM sales.orders AS o JOIN sales.payments AS p ON p.order_id = o.order_id "
             "WHERE o.customer_id = 777", "Seq Scan", "customer_id = 777"),
}
PARTS = {1: ("order", "week"), 2: ("month", "top", "paid")}
not_ready = []


def show(name, problems, more=""):
    print(f"{'WRONG' if problems else 'OK':<8} {name:<12} {more}".rstrip(), flush=True)
    for line in problems:
        print("         " + ascii(line)[1:-1][:110], flush=True)
    if problems:
        not_ready.append(name)


def finish():
    if not_ready:
        print("NOT READY: " + ", ".join(not_ready))
        sys.exit(1)
    print("READY")
    sys.exit()


def psql(database, *words, given=None):
    """Run psql once. It never asks for a password: it takes the one from pg.env."""
    env = os.environ | {"PGDATABASE": database, "PGCLIENTENCODING": "UTF8", "PGCONNECT_TIMEOUT": "10"}
    try:
        done = subprocess.run([PSQL, "-X", "-w", *words], env=env, input=given or "", capture_output=True,
                              encoding="utf-8", errors="replace", timeout=600)
        return done.returncode, done.stdout, done.stderr
    except subprocess.TimeoutExpired:
        return 3, "", "ERROR: still running after ten minutes"


def error(text):
    """The first line that says what went wrong."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    line = next((line for line in lines if "ERROR" in line or "FATAL" in line or "failed" in line), lines[0] if lines else "(nothing)")
    return re.sub(r"^psql:<stdin>:\d+: ", "", line).rpartition(" failed: ")[2]


def run(text):
    """Run SQL in the new database, and stop at the first error."""
    code, screen, errors = psql(TRY, "-q", "-At", "-P", "null=NULL", "-v", "ON_ERROR_STOP=1", "-f", "-", given=text)
    if code:
        raise RuntimeError(error(errors))
    return screen


def rows_of(query, name):
    """The answer of a query. Only top has an order: the others may come in any order."""
    found = run(query + ";").splitlines()
    return found if name == "top" else sorted(found)


def measure(query):
    """Run a query five times. Gives the parts of its plan, the indexes in it, and the time in the middle."""
    screen = run("\n".join([f"EXPLAIN (ANALYZE, FORMAT JSON) {query};\n\\echo =="] * 5))
    runs = [json.loads(one)[0] for one in screen.split("==\n")[:5]]
    todo, parts, indexes = [runs[-1]["Plan"]], [], set()
    while todo:
        node = todo.pop()
        todo += node.get("Plans", [])
        parts.append((node["Node Type"], node.get("Relation Name", "")))
        indexes |= {node["Index Name"]} if "Index Name" in node else set()
    return parts, indexes, statistics.median(one["Execution Time"] for one in runs)


def statements(text):
    text = re.sub(r"--[^\n]*", "", text)
    return [one.strip() for one in text.split(";") if one.strip()]


def read(name):
    return Path(name).read_text(encoding="utf-8", errors="replace").replace("\r", "")


def your_query(name):
    """Your query, without the words EXPLAIN ANALYZE in front of it."""
    if not Path(f"{name}.sql").exists():
        raise RuntimeError("There is no such file here")
    found = statements(read(f"{name}.sql"))
    query = re.sub(r"^EXPLAIN\s*(\([^)]*\)|ANALYZE\b|VERBOSE\b|\s)*", "", found[0], flags=re.IGNORECASE) if found else ""
    if len(found) != 1 or not re.match(r"(SELECT|WITH)\b", query, re.IGNORECASE):
        raise RuntimeError("Expected : one query in the file, with EXPLAIN ANALYZE in front of it")
    return query


def still(parts, gone):
    """The part of the plan that had to go, if it is still there."""
    return next((f"{kind} on {table}" if table else kind for kind, table in parts if gone in kind), None)


def evidence(folder, name):
    """What your file says: the rows, the time, and the text of the plan."""
    file = f"{folder}/{name}.txt"
    if not Path(file).exists():
        raise RuntimeError(f"There is no {file}: nobody measured")
    text = read(file)
    times = re.findall(r"Execution Time: ([\d.]+) ms", text)
    top = re.search(r"actual time=[\d.]+\.\.([\d.]+) rows=(\d+)", text)
    if not times or not top:
        raise RuntimeError(f"{file} has no Execution Time: EXPLAIN alone is a guess, not a measurement")
    if len(times) > 1:
        raise RuntimeError(f"{file} has {len(times)} plans in it. Expected : one")
    if GIVEN[name][2] not in text:
        raise RuntimeError(f"{file} is not the plan of {name}.sql")
    if Decimal(top[1]) > Decimal(times[0]):
        raise RuntimeError(f"{file} does not add up: one step took {top[1]} ms, and all of it {times[0]} ms")
    return int(top[2]), times[0], text


def claimed(name):
    """Your line in claims.csv."""
    if not Path("claims.csv").exists():
        raise RuntimeError("There is no claims.csv here")
    lines = [{(key or "").strip(): (value or "").strip() for key, value in row.items() if not isinstance(value, list)}
             for row in csv.DictReader(read("claims.csv").splitlines())]
    found = [line for line in lines if line.get("query") == name]
    if len(found) != 1:
        raise RuntimeError(f"claims.csv has {len(found)} lines for {name}. Expected : one")
    return found[0]


def same(one, other):
    try:
        return Decimal(one) == Decimal(other)
    except InvalidOperation:
        return False


def check(name):
    """One query: the same rows, another plan, less time, and a claim that stands on two measurements."""
    given, gone, _ = GIVEN[name]
    try:
        query = your_query(name)
        old, right, _, slow = BEFORE[name]
        found = rows_of(query, name)
        if found != right:
            return [f"Expected : {len(right)} rows, as the query gave before", f"Found    : {len(found)} rows"
                    + (", and they are not the same" if len(found) == len(right) else "")], ""
        parts, _, fast = measure(query)
        if still(parts, gone):
            return [f"The plan still has {still(parts, gone)}"], ""
        if fast >= slow:
            return [f"The plan changed, and the query is not faster here: {slow:.2f} ms, then {fast:.2f} ms"], ""
        rows, before, text = evidence("before", name)
        if gone not in text:
            return [f"before/{name}.txt has no {gone} in it. Measure before you make the index"], ""
        if rows != len(right):
            return [f"before/{name}.txt has {rows} rows. Expected : {len(right)}. Run big.sql again, and measure again"], ""
        rows, after, text = evidence("after", name)
        if gone in text:
            return [f"after/{name}.txt still has {gone} in it. Measure again, after the index"], ""
        if rows != len(right):
            return [f"after/{name}.txt has {rows} rows. Expected : {len(right)}"], ""
        strange = set(re.findall(r"(?:using|Index Scan on) (\w+)", text)) - INDEXES
        if strange:
            return [f"after/{name}.txt uses {sorted(strange)[0]}, and indexes.sql does not make it"], ""
        claim = claimed(name)
        for column, value, where in (("rows", str(rows), "the plan"), ("before_ms", before, f"before/{name}.txt"), ("after_ms", after, f"after/{name}.txt")):
            if not same(claim.get(column, ""), value):
                return ["This claim is not what was measured",
                        f"claims.csv : {column} is {claim.get(column) or '(nothing)'}", f"Measured   : {value}, in {where}"], ""
        if Decimal(after) >= Decimal(before):
            return [f"Your own files say that it is not faster: {before} ms, then {after} ms"], ""
    except RuntimeError as problem:
        return [str(problem)], ""
    return [], f"{len(right)} rows, as before. Measured here too: {slow:.2f} ms, then {fast:.2f} ms"


def check_later(names):
    """The rows change. The answers have to stay the answers of the given queries."""
    run(LATER)
    for name in names:
        if name + ".sql" not in not_ready and rows_of(your_query(name), name) != rows_of(GIVEN[name][0], name):
            return [f"{name}.sql is right on the rows of shop, and wrong when the rows change"]
    return []


def make_indexes():
    """Runs your indexes.sql in the new database."""
    if not Path("indexes.sql").exists():
        return ["There is no such file here"]
    text = read("indexes.sql")
    for one in statements(text):
        if not re.match(r"(CREATE\s+(UNIQUE\s+)?INDEX|DROP\s+INDEX|ANALYZE|BEGIN|COMMIT)\b", one, re.IGNORECASE):
            return ["Expected : only CREATE INDEX in this file", f"Found    : {' '.join(one.split())}"]
    try:
        run(text)
    except RuntimeError as problem:
        return [str(problem)]
    return []


def not_used():
    """An index that no query of yours reads."""
    used = set()
    for name in GIVEN:
        try:
            used |= measure(your_query(name))[1]
        except RuntimeError:
            pass
    return [f"No query uses {name}, and every write pays for it" for name in sorted(INDEXES - KEYS - used)][:2]


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    names = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(names)] if names else []


reader = argparse.ArgumentParser(prog="check_fast.py", description="Check the measurements of lecture twenty-three")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("big.sql").exists():
    print("NOT READY: this is not shop-fast. Check pwd.")
    sys.exit(1)
PSQL = shutil.which("psql")
if not PSQL or not os.environ.get("PGPASSWORD"):
    print("NOT READY: this window does not know PostgreSQL. Type source ../../17/shop-db/pg.env, then ask again.")
    sys.exit(1)

code, version, errors = psql("postgres", "-At", "-c", "SHOW server_version")
if code:
    show("PostgreSQL", [error(errors)])
    finish()
show("PostgreSQL", [], version.split()[0])

ALL = "SELECT indexname FROM pg_indexes WHERE schemaname = 'sales';"
try:
    code, _, errors = psql("postgres", "-c", f"CREATE DATABASE {TRY}")
    if code:
        show("new database", [error(errors)])
        finish()
    print("Making the same rows in a new database. It may take a minute.", flush=True)
    run(SHOP)
    KEYS = set(run(ALL).split())
    BEFORE = {}
    for name in PARTS[part]:
        parts, indexes, middle = measure(GIVEN[name][0])
        BEFORE[name] = parts, rows_of(GIVEN[name][0], name), indexes, middle
    problems = make_indexes()
    INDEXES = set(run(ALL).split())
    show("indexes.sql", problems or not_used(), f"{len(INDEXES - KEYS)} indexes")
    for name in PARTS[part]:
        show(name + ".sql", *check(name))
    problems = check_later(PARTS[part])
    if problems:
        show("other rows", problems)
finally:
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {TRY} WITH (FORCE)")
if part == 2:
    show("Git", saved())
finish()
