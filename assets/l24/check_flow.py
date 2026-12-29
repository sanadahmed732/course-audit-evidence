# Checks the flow and the map of lecture twenty-four. Run it from inside shop-flow, after source ../../17/shop-db/pg.env:
#   python ../check_flow.py --part 1
#   python ../check_flow.py --part 2
# Part one makes two new databases, a small shop and an empty warehouse, and removes them at the end. It never touches
# yours. It runs YOUR four files there, one by one, and compares what left the shop with what the accountant sees.
# Then the shop changes, and the four files run again. At the end it follows path.csv from step to step.
# Part two reads design.csv and map.csv, and follows every road from its source to its consumer.
# Screen output is ASCII only.
import argparse
import csv
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal, InvalidOperation
from pathlib import Path

SOURCE, HOUSE = f"check_shop_{os.getpid()}", f"check_warehouse_{os.getpid()}"
TABLES = """
CREATE SCHEMA sales;
CREATE TABLE sales.orders (order_id integer PRIMARY KEY, customer_id integer NOT NULL, ordered_on date NOT NULL,
    amount numeric(10,2) NOT NULL, paid boolean NOT NULL);
CREATE TABLE sales.payments (payment_id integer PRIMARY KEY, order_id integer, paid_on date NOT NULL, amount numeric(10,2) NOT NULL);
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
"""
# What happens in the shop before the second run: a new month, a payment that is corrected, and an order that arrives late.
LATER = """
INSERT INTO sales.payments (payment_id, order_id, paid_on, amount) VALUES
    (11, 3, '2027-01-02', 480.00), (12, 77, '2027-01-03', 15.25), (13, NULL, '2026-11-30', 40.00), (14, 13, '2027-01-04', 480.00);
INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount, paid) VALUES (99, 6, '2026-12-16', 60.00, true), (13, 6, '2027-01-04', 480.00, true);
UPDATE sales.payments SET amount = 330.00 WHERE payment_id = 9;
"""
WAREHOUSE = """
CREATE SCHEMA raw;
CREATE SCHEMA mart;
CREATE TABLE raw.orders (order_id integer, customer_id integer, ordered_on date, amount numeric(10,2), paid boolean);
CREATE TABLE raw.lines (line_id integer, order_id integer, product text, region text, amount numeric(10,2));
CREATE TABLE raw.payments (payment_id integer, order_id integer, paid_on date, amount numeric(10,2));
CREATE TABLE raw.sales (sale_id integer, amount numeric(10,2));
CREATE TABLE mart.ready (month text, orders integer, total numeric(12,2));
"""
MONEY = ("2026-11,510.00,0/2026-12,2834.50,380.00", "2026-11,550.00,40.00/2026-12,2844.50,330.00/2027-01,975.25,15.25")
COPIED = {
    "payments": "payment_id, order_id, paid_on, amount",
    "orders": "order_id, customer_id, ordered_on, amount, paid",
}
STEPS = ("extract", "load", "transform", "serve")
ROAD = {
    "extract": ({"sales.payments", "sales.orders"}, {"lake/payments.csv", "lake/orders.csv"}),
    "load": ({"lake/payments.csv", "lake/orders.csv"}, {"raw.payments", "raw.orders"}),
    "transform": ({"raw.payments", "raw.orders"}, {"mart.money"}),
    "serve": ({"mart.money"}, {"accountant"}),
}
# Part two: the requests as TASK.md has them, the right answer, the words that decide it, and why.
REQUESTS = {
    "manager": "I read the sales by month every morning at 8. I compare three years. Each month I ask for something new.",
    "guard": "Tell me within 5 seconds when a sale is over 1000, while the customer is still at the till.",
    "partner": "Send us a file of the orders every night. The card numbers may never leave the shop.",
    "customer": "Where is my order now? I look at one order, and I want it as it is this minute.",
    "photos": "Keep the photos of every delivery. Nobody has a question for them yet.",
}
DESIGN = {
    ("manager", "pace"): ("batch", "every morning|morning at 8", "Nobody acts on it before the morning"),
    ("manager", "order"): ("ELT", "something new|each month i ask", "The question will change, and only raw rows can answer the next one"),
    ("manager", "store"): ("warehouse", "three years|sales by month", "It reads many rows and few columns, and it must not slow the shop down"),
    ("guard", "pace"): ("streaming", "5 seconds|still at the till", "Tomorrow morning the customer is gone"),
    ("partner", "pace"): ("batch", "every night", "One file each night is what was asked for"),
    ("partner", "order"): ("ETL", "card numbers|never leave", "What may not leave has to go before it is sent"),
    ("customer", "store"): ("database", "one order|this minute|order now", "One row, as it is now: only the shop itself has that"),
    ("photos", "store"): ("lake", "photos|nobody has a question", "Files of any kind, kept until there is a question"),
}
CHOICES = {"pace": ("batch", "streaming"), "order": ("ETL", "ELT"), "store": ("database", "warehouse", "lake")}
SOURCES, STATIONS = {"shop", "till", "camera"}, {"lake", "warehouse", "clean"}
CONSUMERS = {"manager": "shop", "guard": "till", "partner": "shop", "customer": "shop", "archive": "camera"}
not_ready = []


def show(name, problems, more=""):
    print(f"{'WRONG' if problems else 'OK':<8} {name:<18} {more}".rstrip(), flush=True)
    for line in problems:
        print("         " + line.encode("ascii", "backslashreplace").decode()[:110], flush=True)
    if problems:
        not_ready.append(name)


def finish():
    if not_ready:
        print("NOT READY: " + ", ".join(not_ready))
        sys.exit(1)
    print("READY")
    sys.exit()


def psql(database, *words, given=None, where="."):
    """Run psql once. It never asks for a password: it takes the one from pg.env."""
    env = os.environ | {"PGDATABASE": database, "PGCLIENTENCODING": "UTF8", "PGCONNECT_TIMEOUT": "10"}
    try:
        done = subprocess.run([PSQL, "-X", "-w", *words], env=env, input=given or "", capture_output=True, cwd=where,
                              encoding="utf-8", errors="replace", timeout=60)
        return done.returncode, done.stdout, done.stderr
    except subprocess.TimeoutExpired:
        return 3, "", "ERROR: still running after 60 seconds"


def error(text):
    """The first line that says what went wrong."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    line = next((line for line in lines if "rror:" in line.lower() or "FATAL" in line or "No such file" in line), lines[0] if lines else "(nothing)")
    return line.rpartition(" failed: ")[2]


def read(name):
    return Path(name).read_text(encoding="utf-8", errors="replace").replace("\r", "")


def ours(database, text):
    """Work of the checker itself. When it does not succeed, there is nothing to check."""
    code, screen, errors = psql(database, "-q", "--csv", "-v", "ON_ERROR_STOP=1", "-f", "-", given=text)
    if code:
        raise RuntimeError(error(errors))
    return [row for row in csv.reader(io.StringIO(screen)) if row]


def number(text):
    try:
        return Decimal(text)
    except InvalidOperation:
        return text


def alike(one, other):
    return [[number(cell) for cell in row] for row in one] == [[number(cell) for cell in row] for row in other]


def line(row):
    return " | ".join(cell or "NULL" for cell in row)


def differ(right, found):
    """The first row that is not as expected."""
    if len(right) != len(found):
        return [f"Expected : {len(right) - 1} rows", f"Found    : {len(found) - 1} rows"]
    return next(([f"Expected : {line(a)}", f"Found    : {line(b)}"] for a, b in zip(right, found) if not alike([a], [b])), [])


def step(name, database, work):
    """Runs one of your files, as you do, and says what stopped it."""
    if not Path(f"bank/{name}.sql").exists():
        raise RuntimeError("There is no such file here")
    for one in re.findall(r"^\s*\\\S+", read(f"bank/{name}.sql"), re.MULTILINE):
        if one.strip() not in (r"\copy", r"\echo"):
            raise RuntimeError(f"Expected : SQL and \\copy, and not {one.strip()}")
    code, screen, errors = psql(database, "--csv", "-q", "-f", f"bank/{name}.sql", where=work)
    if code or "ERROR" in errors or "error:" in errors:
        raise RuntimeError(error(errors))
    return [row for row in csv.reader(io.StringIO(screen)) if row]


def check_extract(work):
    everything = "".join(f"SELECT {columns} FROM sales.{table} ORDER BY 1;" for table, columns in COPIED.items())
    before = ours(SOURCE, everything)
    step("extract", SOURCE, work)
    if ours(SOURCE, everything) != before:
        return ["The shop itself changed. An extract only reads"]
    for table, columns in COPIED.items():
        file = Path(work, "lake", f"{table}.csv")
        if not file.exists():
            return [f"There is no lake/{table}.csv after it"]
        found = [row for row in csv.reader(io.StringIO(file.read_text(encoding="utf-8", errors="replace"))) if row]
        right = ours(SOURCE, f"SELECT {columns} FROM sales.{table} ORDER BY 1;")
        if not found or found[0] != right[0]:
            return [f"lake/{table}.csv", f"Expected : {line(right[0])}", f"Found    : {line(found[0]) if found else '(nothing)'}"]
        problems = differ(right, found[:1] + sorted(found[1:], key=lambda row: (len(row[0]), row[0])))
        if problems:
            return [f"lake/{table}.csv is not what is in the shop", *problems]
    return []


def check_load(work):
    step("load", HOUSE, work)
    for table, columns in COPIED.items():
        problems = differ(ours(SOURCE, f"SELECT {columns} FROM sales.{table} ORDER BY 1;"), ours(HOUSE, f"SELECT {columns} FROM raw.{table} ORDER BY 1;"))
        if problems:
            return [f"raw.{table} is not what is in the file", *problems]
    return []


def check_transform(work, right):
    step("transform", HOUSE, work)
    found = ours(HOUSE, "SELECT month, received, unknown FROM mart.money ORDER BY month;")
    problems = differ([["month", "received", "unknown"]] + right, found)
    if problems:
        sent = sum(Decimal(row[1]) for row in right)
        seen = sum((number(row[1]) for row in found[1:] if isinstance(number(row[1]), Decimal)), Decimal(0))
        if seen < sent:
            problems.append(f"{sent - seen} left the shop, and never reached the accountant")
        elif seen > sent:
            problems.append(f"The accountant sees {seen - sent} that the bank never sent")
    return problems


def check_serve(work, right):
    return differ([["month", "received", "unknown"]] + right, step("serve", HOUSE, work) or [[]])


def check_flow():
    """The four files, on the shop as it is, and again after the shop has changed."""
    done = {}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
        for name in ("lake", "out"):
            Path(work, name).mkdir()
        shutil.copytree("bank", Path(work, "bank"))
        ours(SOURCE, TABLES)
        ours(HOUSE, WAREHOUSE)
        for again, rows in enumerate(MONEY):
            right = [row.split(",") for row in rows.split("/")]
            if again:
                ours(SOURCE, LATER)
            for name, look, more in (("extract", check_extract, ()), ("load", check_load, ()), ("transform", check_transform, (right,)), ("serve", check_serve, (right,))):
                try:
                    done[name] = look(work, *more)
                except RuntimeError as problem:
                    done[name] = [str(problem)]
                if done[name]:
                    if again:
                        done[name].insert(0, "The first run is right. Then the shop changed, and the second run is not")
                    return done
    return done


def table(name, columns):
    """A CSV file of yours, as rows."""
    if not Path(name).exists():
        raise RuntimeError("There is no such file here")
    rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(read(name))) if any(cell.strip() for cell in row)]
    if not rows or rows[0] != columns:
        raise RuntimeError(f"Expected : {','.join(columns)} in the first line")
    for row in rows[1:]:
        if len(row) != len(columns):
            raise RuntimeError(f"Expected : {len(columns)} columns in the line {','.join(row)}")
    return rows[1:]


def check_path():
    """Follows path.csv: each step reads what an earlier step wrote, and the names are really in its file."""
    rows = table("path.csv", ["step", "reads", "writes", "file"])
    if [row[0] for row in rows] != list(STEPS):
        return ["Expected : " + ", ".join(STEPS), "Found    : " + (", ".join(row[0] for row in rows) or "(nothing)")]
    written = {"sales.payments", "sales.orders"}
    for name, reads, writes, file in rows:
        lost = [one for one in reads.split() if one not in written]
        if lost:
            return [f"The road is cut: {name} reads {lost[0]}, and nothing before it writes that"]
        written |= set(writes.split())
        for title, found, right in (("reads", set(reads.split()), ROAD[name][0]), ("writes", set(writes.split()), ROAD[name][1])):
            if found != right:
                return [f"{name} {title}", "Expected : " + " ".join(sorted(right)), "Found    : " + (" ".join(sorted(found)) or "(nothing)")]
        if file != f"bank/{name}.sql":
            return [f"Expected : bank/{name}.sql in the line of {name}", f"Found    : {file or '(nothing)'}"]
        missing = [one for one in reads.split() + writes.split() if one != "accountant" and Path(file).exists() and one not in read(file)]
        if missing:
            return [f"path.csv says {missing[0]}, and {file} does not"]
    return []


def words(text):
    return re.sub(r"[^a-z0-9 ]", "", " ".join(text.lower().split()))


def check_design():
    """Every choice, and the words of the request that decide it."""
    rows = {(row[0], row[1]): row[2:] for row in table("design.csv", ["request", "question", "answer", "why"])}
    problems = []
    for (request, question), (right, decides, because) in DESIGN.items():
        answer, why = rows.get((request, question), ["", ""])
        if answer.lower() not in map(str.lower, CHOICES[question]):
            problems.append(f"{request}, {question}: Expected {' or '.join(CHOICES[question])}. Found {answer or '(nothing)'}")
        elif answer.lower() != right.lower():
            problems += [f"{request}, {question}: {answer} is not what this request needs", because]
        elif len(words(why).split()) < 2 or words(why) not in words(REQUESTS[request]):
            problems.append(f"{request}, {question}: why is '{why}'. Copy the words of the request")
        elif not re.search(decides, words(why)):
            problems.append(f"{request}, {question}: '{why}' is in the request, and it does not decide this")
    return problems[:4]


def roads(edges, place, seen=()):
    """Every road that ends at this place, as a list of edges."""
    into = [edge for edge in edges if edge[1] == place]
    if place in seen:
        raise RuntimeError(f"The map goes round in a circle at {place}")
    if not into:
        return [[]]
    return [road + [edge] for edge in into for road in roads(edges, edge[0], (*seen, place))]


def check_map():
    """Follows every road from the source that a consumer needs. The lake joins roads, so the others do not matter."""
    edges = table("map.csv", ["from", "to", "how"])
    places = SOURCES | STATIONS | set(CONSUMERS)
    for start, end, how in edges:
        for one in (start, end):
            if one not in places:
                return [f"There is no {one or '(empty name)'} in TASK.md"]
        if how not in ("batch", "streaming", "direct"):
            return [f"{start} to {end}", "Expected : batch, streaming or direct", f"Found    : {how or '(nothing)'}"]
        if end in SOURCES:
            return [f"{end} is a source: nothing goes into it"]
        if start in CONSUMERS:
            return [f"{start} is a consumer: nothing goes out of it"]
    for one in sorted(STATIONS):
        if any(edge[1] == one for edge in edges) != any(edge[0] == one for edge in edges):
            return [f"The road is cut at {one}: something goes in and nothing comes out, or the other way round"]
    for name, source in CONSUMERS.items():
        found = [road for road in roads(edges, name) if road and road[0][0] == source]
        if not found:
            return [f"No road goes from {source} to {name}"]
        for road in found:
            via, hows = [edge[0] for edge in road], {edge[2] for edge in road}
            text = " > ".join([*via, name])
            if name == "manager" and (via != ["shop", "lake", "warehouse"] or hows != {"batch"}):
                return [text, "Expected : shop, lake, warehouse, all in batch. The raw rows stay in the lake for the next question"]
            if name == "guard" and hows != {"streaming"}:
                return [text, f"One step is {(hows - {'streaming'}).pop()}, so the guard waits longer than 5 seconds"]
            if name == "guard" and "warehouse" in via:
                return [text, "The warehouse is for the big questions. The guard needs one sale, now"]
            if name == "partner" and "clean" not in via:
                return [text, "The card numbers go out with the file: nothing takes them out"]
            if name == "partner" and via.index("clean") != 1:
                return [text, f"The card numbers are already in {via[1]}: take them out first"]
            if name == "partner" and hows != {"batch"}:
                return [text, "Expected : batch, one file every night"]
            if name == "customer" and (via != ["shop"] or hows != {"direct"}):
                return [text, "Expected : direct from shop. A copy is already old"]
            if name == "archive" and ("lake" not in via or "warehouse" in via):
                return [text, "Expected : by way of the lake: photos do not fit in a table of the warehouse"]
    return []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    names = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(names)] if names else []


def look(name, check):
    try:
        show(name, check())
    except RuntimeError as problem:
        show(name, [str(problem)])


reader = argparse.ArgumentParser(prog="check_flow.py", description="Check the flow and the map of lecture twenty-four")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("warehouse.sql").exists():
    print("NOT READY: this is not shop-flow. Check pwd.")
    sys.exit(1)
if part == 2:
    look("design.csv", check_design)
    look("map.csv", check_map)
    show("Git", saved())
    finish()

PSQL = shutil.which("psql")
if not PSQL or not os.environ.get("PGPASSWORD"):
    print("NOT READY: this window does not know PostgreSQL. Type source ../../17/shop-db/pg.env, then ask again.")
    sys.exit(1)
code, version, errors = psql("postgres", "-At", "-c", "SHOW server_version")
if code:
    show("PostgreSQL", [error(errors)])
    finish()
show("PostgreSQL", [], version.split()[0])
if not Path("bank").is_dir():
    show("bank", ["There is no such folder here"])
    finish()
try:
    for name in (SOURCE, HOUSE):
        code, _, errors = psql("postgres", "-c", f"CREATE DATABASE {name}")
        if code:
            show("new database", [error(errors)])
            finish()
    results = check_flow()
finally:
    for name in (SOURCE, HOUSE):
        psql("postgres", "-c", f"DROP DATABASE IF EXISTS {name} WITH (FORCE)")
for name in STEPS:
    if name in results:
        show(f"bank/{name}.sql", results[name])
    else:
        print(f"{'NOT RUN':<8} bank/{name}.sql")
look("path.csv", check_path)
finish()
