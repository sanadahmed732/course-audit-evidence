# Checks the history of lecture twenty-seven. Run it from inside shop-history, after source ../../17/shop-db/pg.env:
#   python ../check_history.py --part 1
#   python ../check_history.py --part 2
# It makes a new database with other customers, and removes it at the end. It never touches yours.
# Part one reads types.csv, runs YOUR dim.sql, and then YOUR load.sql, night after night: a first load, moves, a name that is
# spelled right, a level that comes and goes, a night with no news, and a night that breaks halfway.
# Part two fills a placeholder with YOUR load.sql, and runs YOUR timeline.sql and repoint.sql on other versions.
# Screen output is ASCII only.
import argparse
import csv
import io
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HOUSE = f"check_history_{os.getpid()}"
END = "9999-12-31"
not_ready = []

SHOP = """
DROP SCHEMA IF EXISTS sales, mart CASCADE;
CREATE SCHEMA sales;
CREATE SCHEMA mart;
CREATE TABLE sales.customers (customer_id integer PRIMARY KEY, name text NOT NULL, area text NOT NULL, level text, changed_on date NOT NULL);
CREATE TABLE sales.orders (order_id integer PRIMARY KEY, customer_id integer NOT NULL, ordered_on date NOT NULL, amount numeric(10,2) NOT NULL);
INSERT INTO sales.customers VALUES (7, 'Nour', 'East', 'Regular', '2026-10-01'), (8, 'Hnai', 'West', NULL, '2026-10-02'),
    (9, 'Laila', 'East', 'Gold', '2026-10-03'), (12, 'Samir', 'Center', NULL, '2026-10-04');
"""
FIRST = ["7|Nour|East|Regular|2026-10-01|END|t", "8|Hnai|West||2026-10-02|END|t", "9|Laila|East|Gold|2026-10-03|END|t", "12|Samir|Center||2026-10-04|END|t"]
# Each night: what happens in the shop, and all the versions that have to be there after the load.
NIGHTS = (
    ("Customer 7 moved, 8 is spelled right, 12 got a first level, 15 is new",
     """UPDATE sales.customers SET area = 'West', changed_on = '2026-11-10' WHERE customer_id = 7;
        UPDATE sales.customers SET name = 'Hani', changed_on = '2026-11-11' WHERE customer_id = 8;
        UPDATE sales.customers SET level = 'Gold', changed_on = '2026-11-12' WHERE customer_id = 12;
        INSERT INTO sales.customers VALUES (15, 'Dina', 'Center', NULL, '2026-11-13');""",
     ["7|Nour|East|Regular|2026-10-01|2026-11-10|f", "7|Nour|West|Regular|2026-11-10|END|t", "8|Hani|West||2026-10-02|END|t", "9|Laila|East|Gold|2026-10-03|END|t",
      "12|Samir|Center||2026-10-04|2026-11-12|f", "12|Samir|Center|Gold|2026-11-12|END|t", "15|Dina|Center||2026-11-13|END|t"]),
    ("Customer 7 moved again and is spelled right, 9 lost the level, 15 got a new area and a new level",
     """UPDATE sales.customers SET name = 'Noor', area = 'Center', changed_on = '2026-12-01' WHERE customer_id = 7;
        UPDATE sales.customers SET level = NULL, changed_on = '2026-12-02' WHERE customer_id = 9;
        UPDATE sales.customers SET area = 'East', level = 'Regular', changed_on = '2026-12-03' WHERE customer_id = 15;""",
     ["7|Noor|East|Regular|2026-10-01|2026-11-10|f", "7|Noor|West|Regular|2026-11-10|2026-12-01|f", "7|Noor|Center|Regular|2026-12-01|END|t", "8|Hani|West||2026-10-02|END|t",
      "9|Laila|East|Gold|2026-10-03|2026-12-02|f", "9|Laila|East||2026-12-02|END|t", "12|Samir|Center||2026-10-04|2026-11-12|f", "12|Samir|Center|Gold|2026-11-12|END|t",
      "15|Dina|Center||2026-11-13|2026-12-03|f", "15|Dina|East|Regular|2026-12-03|END|t"]),
    ("Customer 7 went back to an earlier area",
     "UPDATE sales.customers SET area = 'West', changed_on = '2026-12-20' WHERE customer_id = 7;",
     ["7|Noor|East|Regular|2026-10-01|2026-11-10|f", "7|Noor|West|Regular|2026-11-10|2026-12-01|f", "7|Noor|Center|Regular|2026-12-01|2026-12-20|f", "7|Noor|West|Regular|2026-12-20|END|t",
      "8|Hani|West||2026-10-02|END|t", "9|Laila|East|Gold|2026-10-03|2026-12-02|f", "9|Laila|East||2026-12-02|END|t", "12|Samir|Center||2026-10-04|2026-11-12|f",
      "12|Samir|Center|Gold|2026-11-12|END|t", "15|Dina|Center||2026-11-13|2026-12-03|f", "15|Dina|East|Regular|2026-12-03|END|t"]),
)
COLUMNS = ("customer_key", "customer_id", "customer", "area", "level", "valid_from", "valid_to", "is_current")
VERSIONS = "SELECT customer_id, customer, area, coalesce(level, ''), valid_from, valid_to, is_current, customer_key FROM mart.dim_customer ORDER BY customer_id, valid_from, valid_to"
TYPES = {"the name had a spelling mistake": "1", "the customer moved and the reports go by area": "2",
         "the level went from Regular to Gold and the owner compares levels by month": "2", "the date of birth was typed wrong": "1",
         "the customer has a new phone number and no report asks for it": "1", "a product went to another category and the old reports must stay as they were": "2"}
BECAUSE = {"1": "The old value was never true, or nobody asks for it: write over it", "2": "The old value was true in its time, and a report needs it: keep it"}
# Part two stands on tables of its own, with no guards, so that broken rows can be there.
PLAIN = """
DROP SCHEMA IF EXISTS sales, mart CASCADE;
CREATE SCHEMA sales;
CREATE SCHEMA mart;
CREATE TABLE sales.orders (order_id integer PRIMARY KEY, customer_id integer NOT NULL, ordered_on date NOT NULL, amount numeric(10,2) NOT NULL);
CREATE TABLE mart.dim_customer (customer_key integer PRIMARY KEY, customer_id integer, customer text, area text, level text, valid_from date, valid_to date, is_current boolean);
CREATE TABLE mart.fact_orders (order_id integer PRIMARY KEY, customer_key integer NOT NULL REFERENCES mart.dim_customer, day date NOT NULL, amount numeric(10,2) NOT NULL);
"""
HEALTHY = """
INSERT INTO mart.dim_customer VALUES (71, 1, 'Nour', 'East', NULL, '2026-10-01', '2026-11-10', false), (64, 1, 'Nour', 'West', NULL, '2026-11-10', '2026-12-01', false),
    (68, 1, 'Nour', 'East', NULL, '2026-12-01', '9999-12-31', true), (62, 4, 'Samir', 'Center', 'Gold', '2026-10-05', '9999-12-31', true);
"""
BROKEN = """
INSERT INTO mart.dim_customer VALUES (51, 2, 'Hani', 'West', NULL, '2026-10-01', '2026-11-10', false), (52, 2, 'Hani', 'East', NULL, '2026-11-11', '9999-12-31', true),
    (54, 3, 'Laila', 'East', NULL, '2026-10-01', '2026-11-20', false), (53, 3, 'Laila', 'Center', NULL, '2026-11-15', '9999-12-31', true),
    (59, 5, 'Dina', 'East', NULL, '2026-10-01', '2026-10-20', false), (58, 5, 'Dina', 'West', NULL, '2026-10-25', '2026-11-30', false),
    (57, 5, 'Dina', 'East', NULL, '2026-11-30', '2026-12-10', false), (56, 5, 'Dina', 'Center', NULL, '2026-12-08', '9999-12-31', true);
"""
FAULTS = [["2", "2026-11-10", "2026-11-11"], ["3", "2026-11-20", "2026-11-15"], ["5", "2026-10-20", "2026-10-25"], ["5", "2026-12-10", "2026-12-08"]]
ORDERS = """
INSERT INTO mart.dim_customer VALUES (90, 6, 'Huda', 'Center', NULL, '1900-01-01', '2026-12-05', false), (61, 6, 'Huda', 'West', NULL, '2026-12-05', '9999-12-31', true);
INSERT INTO sales.orders VALUES (1, 1, '2026-10-15', 100.00), (2, 1, '2026-11-09', 40.00), (3, 1, '2026-11-10', 60.00), (4, 1, '2026-12-01', 75.00), (5, 1, '2026-12-22', 20.00),
    (6, 4, '2026-10-05', 30.00), (7, 4, '2026-12-24', 35.00), (8, 6, '2026-09-30', 55.00), (9, 6, '2026-12-05', 65.00), (10, 6, '2026-12-04', 15.00);
INSERT INTO mart.fact_orders VALUES (1, 71, '2026-10-15', 100.00), (2, 71, '2026-11-09', 40.00), (3, 71, '2026-11-10', 60.00), (4, 64, '2026-12-01', 75.00), (5, 64, '2026-12-22', 20.00),
    (6, 62, '2026-10-05', 30.00), (7, 62, '2026-12-24', 35.00), (8, 90, '2026-09-30', 55.00), (9, 90, '2026-12-05', 65.00), (10, 90, '2026-12-04', 15.00);
"""
STAND = {"1": "71", "2": "71", "3": "64", "4": "68", "5": "68", "6": "62", "7": "62", "8": "90", "9": "61", "10": "90"}


def show(name, problems, more=""):
    print(f"{'WRONG' if problems else 'OK':<8} {name:<18} {more}".rstrip(), flush=True)
    for line in problems:
        print("         " + line.encode("ascii", "backslashreplace").decode()[:115], flush=True)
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
        done = subprocess.run([PSQL, "-X", "-w", *words], env=env, input=given or "", capture_output=True, encoding="utf-8", errors="replace", timeout=60)
        return done.returncode, done.stdout, done.stderr
    except subprocess.TimeoutExpired:
        return 3, "", "ERROR: still running after 60 seconds"


def error(text):
    """The first line that says what went wrong."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    line = next((line for line in lines if "rror:" in line.lower() or "FATAL" in line or "No such file" in line), lines[0] if lines else "(nothing)")
    return line.rpartition(" failed: ")[2]


def ours(text):
    """Work of the checker itself: the rows, with no names of columns."""
    code, screen, errors = psql(HOUSE, "-q", "--csv", "-t", "-v", "ON_ERROR_STOP=1", "-f", "-", given="SET client_min_messages = warning;\n" + text)
    if code:
        raise RuntimeError(error(errors))
    return [row for row in csv.reader(io.StringIO(screen)) if row]


def look_inside(name):
    if not Path(name).exists():
        raise RuntimeError("There is no such file here")
    for one in re.findall(r"^\s*\\\S+", Path(name).read_text(encoding="utf-8", errors="replace"), re.MULTILINE):
        if one.strip() not in (r"\echo", r"\set"):
            raise RuntimeError(f"Expected : SQL only, and not {one.strip()}")


def run(name):
    """Runs one of your files, as you do, and gives the rows that it shows."""
    look_inside(name)
    code, screen, errors = psql(HOUSE, "-q", "--csv", "-f", name)
    if code or "ERROR" in errors or "error:" in errors:
        raise RuntimeError(f"{name}: {error(errors)}")
    return [row for row in csv.reader(io.StringIO(screen)) if row]


def line(row):
    return " | ".join(cell or "NULL" for cell in row)


def look_types():
    if not Path("types.csv").exists():
        return ["There is no such file here"]
    rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(Path("types.csv").read_text(encoding="utf-8", errors="replace"))) if any(cell.strip() for cell in row)]
    if not rows or rows[0] != ["change", "type"]:
        return ["Expected : change,type in the first line"]
    said = {row[0]: row[1].lower().removeprefix("type").strip() for row in rows[1:] if len(row) == 2}
    problems = []
    for change, right in TYPES.items():
        if said.get(change) not in ("1", "2"):
            problems.append(f"{change}: Expected 1 or 2. Found {said.get(change) or '(nothing)'}")
        elif said[change] != right:
            problems += [f"{change}: it is not {said[change]}", BECAUSE[right]]
    return problems


def takes(rows):
    """Tries to put rows in the dimension, and takes them out again. Gives the error, or nothing."""
    values = ", ".join(f"(900, 'x', 'x', NULL, '{a}', '{b}', {c})" for a, b, c in rows)
    code, _, errors = psql(HOUSE, "-q", "-v", "ON_ERROR_STOP=1", "-f", "-", given="BEGIN;\nINSERT INTO mart.dim_customer (customer_id, customer, area, level, valid_from, valid_to, is_current) "
                           f"VALUES {values};\nROLLBACK;\n")
    return error(errors) if code else ""


def look_dim():
    run("dim.sql")
    found = [row[0] for row in ours("SELECT a.attname FROM pg_attribute AS a WHERE a.attrelid = to_regclass('mart.dim_customer') AND a.attnum > 0 AND NOT a.attisdropped ORDER BY a.attnum")]
    if not found:
        return ["There is no mart.dim_customer"]
    for column in COLUMNS:
        if column not in found:
            return [f"dim_customer has no {column}"]
    key = [row[0] for row in ours("SELECT a.attname FROM pg_index AS i JOIN pg_attribute AS a ON a.attrelid = i.indrelid AND a.attnum = ANY (i.indkey) "
                                  "WHERE i.indisprimary AND i.indrelid = 'mart.dim_customer'::regclass")]
    if key != ["customer_key"]:
        return [f"PRIMARY KEY: Expected customer_key. Found {' '.join(key) or 'none'}", "customer_id is there once for each version, so it cannot be the key"]
    said = takes([("2026-01-01", "2026-02-01", "false"), ("2026-02-01", END, "true")])
    if said:
        return ["The table does not take a closed version and a current one of the same customer", said]
    if not takes([("2026-01-01", "2026-02-01", "true"), ("2026-02-01", END, "true")]):
        return ["The table takes two current versions of one customer", "Expected : a unique index on customer_id that looks at the current versions only"]
    return []


def compare(right):
    """All the versions that are there, against all the versions that should be there."""
    right = [one.replace("END", END).split("|") for one in right]
    found = [row[:7] for row in ours(VERSIONS)]
    if found == right:
        return []
    lost, extra = [row for row in right if row not in found], [row for row in found if row not in right]
    who = (lost or extra or found)[0][0]
    was, now = (sum(row[0] == who for row in rows) for rows in (right, found))
    problems = [f"Customer {who}: Expected {was} {'version' if was == 1 else 'versions'}. Found {now}"] if was != now else []
    problems += [f"Expected : {line(row)}" for row in lost[:1]]
    problems += [f"Found    : {line(row)}" for row in [row for row in extra if row[0] == who][:1]]
    if not lost and not extra:
        problems.append("The same version is there more than once")
    closed = [row for row in lost if row[0] == who and row[6] == "f"]
    if now < was and closed:
        after = next(row for row in right if row[0] == who and row[4] == closed[0][5])
        if closed[0][3] != after[3] and closed[0][2] == after[2]:
            problems.append(f"The level went from {closed[0][3] or 'NULL'} to {after[3] or 'NULL'}. With NULL on one side, <> says neither yes nor no")
    return problems


def look_first():
    run("load.sql")
    return compare(FIRST)


def keys():
    return {(row[0], row[4]): row[7] for row in ours(VERSIONS)}


def look_nights():
    for title, change, right in NIGHTS:
        before = keys()
        ours(change)
        run("load.sql")
        problems = compare(right)
        if problems:
            return [title, *problems]
        after = keys()
        if any(after[version] != key for version, key in before.items()):
            return [title, "The versions that were there already have new keys, and the facts point to the old ones"]
        if len(set(after.values())) != len(after):
            return [title, "Two versions have the same customer_key"]
    return []


def look_quiet():
    before = ours(VERSIONS)
    run("load.sql")
    return [] if ours(VERSIONS) == before else ["Nothing changed in the shop, and the table is not the same after another run", *compare(NIGHTS[-1][2])]


def look_break():
    """The insert breaks on purpose. What came before it has to be undone."""
    before = ours(VERSIONS)
    ours("""UPDATE sales.customers SET area = 'East', changed_on = '2026-12-27' WHERE customer_id = 8;
        CREATE FUNCTION mart.stop_it() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'stopped on purpose'; END $$;
        CREATE TRIGGER stop_it BEFORE INSERT ON mart.dim_customer FOR EACH ROW EXECUTE FUNCTION mart.stop_it();""")
    psql(HOUSE, "-q", "-f", "load.sql")
    after = ours(VERSIONS)
    ours("DROP TRIGGER stop_it ON mart.dim_customer; DROP FUNCTION mart.stop_it();")
    if after != before:
        return ["The insert broke on purpose, and customer 8 was left with no current version", "Expected : all the steps in one transaction, so that a broken night changes nothing"]
    run("load.sql")
    right = [one for one in NIGHTS[-1][2] if not one.startswith("8|")]
    right[4:4] = ["8|Hani|West||2026-10-02|2026-12-27|f", "8|Hani|East||2026-12-27|END|t"]
    return compare(right)


def look_fill():
    ours(SHOP)
    run("dim.sql")
    run("load.sql")
    ours("""INSERT INTO mart.dim_customer (customer_id, customer, area, valid_from, valid_to, is_current) VALUES (20, 'Not known yet', 'Not known yet', '1900-01-01', '9999-12-31', true),
        (21, 'Not known yet', 'Not known yet', '1900-01-01', '9999-12-31', true);""")
    run("load.sql")
    key = {row[0]: row[7] for row in ours(VERSIONS)}
    if ours("SELECT customer_id, area FROM mart.dim_customer WHERE customer_id IN (20, 21) ORDER BY 1") != [["20", "Not known yet"], ["21", "Not known yet"]]:
        return ["The placeholders changed before their customers arrived"]
    ours("INSERT INTO sales.customers VALUES (20, 'Huda', 'Center', 'Gold', '2026-12-15');")
    run("load.sql")
    rows = [row for row in ours(VERSIONS) if row[0] == "20"]
    if len(rows) != 1:
        return ["Customer 20 arrived, and she had a placeholder", f"Expected : 1 version. Found {len(rows)}", "First fill the placeholder with the name, the area and the level, and look for changes after that"]
    if rows[0][7] != key["20"]:
        return ["The placeholder has a new customer_key, and the order points to the old one"]
    if rows[0][1:4] != ["Huda", "Center", "Gold"] or rows[0][5:7] != [END, "t"]:
        return ["Expected : 20 | Huda | Center | Gold, and still current", f"Found    : {line(rows[0][:7])}"]
    ours("UPDATE sales.customers SET area = 'West', changed_on = '2026-12-20' WHERE customer_id = 20;")
    run("load.sql")
    rows = [row[2:3] + row[5:7] for row in ours(VERSIONS) if row[0] == "20"]
    if rows != [["Center", "2026-12-20", "f"], ["West", END, "t"]]:
        return ["Customer 20 moved after that", f"Expected : 2 versions, Center until 2026-12-20 and then West. Found {len(rows)}"]
    return []


def look_timeline():
    ours(PLAIN + HEALTHY + BROKEN)
    names = ["customer_id", "valid_to", "next_from"]
    found = run("timeline.sql")
    if not found or found[0] != names:
        return [f"Expected : {line(names)}", f"Found    : {line(found[0]) if found else '(nothing)'}"]
    if found[1:] != FAULTS:
        lost, extra = [row for row in FAULTS if row not in found[1:]], [row for row in found[1:] if row not in FAULTS]
        if not lost and not extra:
            return ["The rows are right, and their order is not. Expected : by customer_id and valid_to"]
        return [f"Expected : {len(FAULTS)} rows. Found {len(found) - 1}"] + [f"Lost     : {line(row)}" for row in lost[:1]] + [f"Not asked: {line(row)}" for row in extra[:1]]
    ours("TRUNCATE mart.dim_customer CASCADE;" + HEALTHY)
    found = run("timeline.sql")
    return [] if found == [names] else [f"Every version here is healthy. Expected : no rows. Found {len(found) - 1}"]


def look_repoint():
    ours(PLAIN + HEALTHY + ORDERS)
    rest = "SELECT order_id, day, amount FROM mart.fact_orders ORDER BY order_id"
    before, versions = ours(rest), ours("SELECT * FROM mart.dim_customer ORDER BY 1")
    for title in ("", "repoint.sql ran twice"):
        run("repoint.sql")
        if ours(rest) != before:
            return ["Only customer_key may change in fact_orders, and the rows are not the same any more"]
        if ours("SELECT * FROM mart.dim_customer ORDER BY 1") != versions:
            return ["repoint.sql changed the dimension. Expected : an UPDATE on mart.fact_orders only"]
        about = {row[0]: row[1:] for row in ours("SELECT customer_key, valid_from, area, is_current FROM mart.dim_customer")}
        now = dict(ours("SELECT order_id, customer_key FROM mart.fact_orders ORDER BY order_id"))
        day = {row[0]: row[1] for row in before}
        wrong = [order for order in STAND if now[order] != STAND[order]]
        if wrong:
            first = next((order for order in wrong if about[STAND[order]][1] != about[now[order]][1]), wrong[0])
            right, found = about[STAND[first]], about[now[first]]
            problems = [title] if title else []
            problems += [f"{len(wrong)} of {len(STAND)} orders are not on the version of their day", f"Expected : order {first} of {day[first]} on the version from {right[0]}, {right[1]}",
                         f"Found    : it is on the version from {found[0]}, {found[1]}"]
            if all(about[now[order]][2] == "t" for order in wrong):
                problems.append("That is the version of today. The old reports move with it, so ask with the day of the order")
            return problems
    return []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    names = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(names)] if names else []


def look(steps, chain):
    """In a chain each step needs the one before it, so the first problem stops the rest."""
    stopped = False
    for name, check in steps:
        if stopped and chain:
            print(f"{'NOT RUN':<8} {name}")
            continue
        try:
            problems = check()
        except RuntimeError as problem:
            problems = [str(problem)]
        show(name, problems[:6])
        stopped = stopped or bool(problems)


reader = argparse.ArgumentParser(prog="check_history.py", description="Check the history of lecture twenty-seven")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("late_move.sql").exists():
    print("NOT READY: this is not shop-history. Check pwd.")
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
code, _, errors = psql("postgres", "-c", f"CREATE DATABASE {HOUSE}")
if code:
    show("new database", [error(errors)])
    finish()
try:
    if part == 1:
        ours(SHOP)
        look((("types.csv", look_types),), False)
        look((("dim.sql", look_dim), ("first load", look_first), ("three nights", look_nights), ("a quiet night", look_quiet), ("a broken night", look_break)), True)
    else:
        look((("load.sql", look_fill), ("timeline.sql", look_timeline), ("repoint.sql", look_repoint)), False)
finally:
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {HOUSE} WITH (FORCE)")
show("Git", saved())
finish()
