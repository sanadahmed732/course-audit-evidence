# Checks the stars of lecture twenty-six. Run it from inside shop-star, after source ../../17/shop-db/pg.env:
#   python ../check_star.py --part 1
#   python ../check_star.py --part 2
# It makes a new database with a small shop of its own, and removes it at the end. It never touches yours.
# Part one looks at grain.csv, and at Git: was the grain there before the tables? Then it runs YOUR returns.sql, and counts
# each row and each pound. Then more slips arrive, and your file runs again.
# Part two reads measures.csv, and runs YOUR closing.sql and compare.sql on other numbers.
# Screen output is ASCII only.
import argparse
import csv
import io
import os
import re
import shutil
import subprocess
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

HOUSE = f"check_star_{os.getpid()}"
not_ready = []

SHOP = """
CREATE SCHEMA sales;
CREATE TABLE sales.departments (department_id integer PRIMARY KEY, name text NOT NULL);
CREATE TABLE sales.categories (category_id integer PRIMARY KEY, name text NOT NULL, department_id integer NOT NULL);
CREATE TABLE sales.products (product_id integer PRIMARY KEY, code text NOT NULL UNIQUE, name text NOT NULL, unit text NOT NULL, category_id integer NOT NULL);
CREATE TABLE sales.customers (customer_id integer PRIMARY KEY, name text NOT NULL, area text NOT NULL);
CREATE TABLE sales.branches (branch_id integer PRIMARY KEY, name text NOT NULL);
CREATE TABLE sales.orders (order_id integer PRIMARY KEY, customer_id integer, branch_id integer NOT NULL, ordered_on date NOT NULL,
    packed_on date, delivered_on date, delivery_fee numeric(10,2) NOT NULL);
CREATE TABLE sales.lines (order_id integer, product_id integer, quantity integer NOT NULL, price numeric(10,2) NOT NULL, PRIMARY KEY (order_id, product_id));
INSERT INTO sales.departments VALUES (1, 'Food'), (2, 'Home');
INSERT INTO sales.categories VALUES (1, 'Grains', 1), (2, 'Oils', 1), (3, 'Drinks', 1), (4, 'Cleaning', 2);
INSERT INTO sales.products VALUES (1, 'RICE', 'Rice', 'kg', 1), (2, 'PASTA', 'Pasta', 'box', 1), (3, 'OIL', 'Oil', 'bottle', 2), (4, 'TEA', 'Tea', 'box', 3), (5, 'SOAP', 'Soap', 'bar', 4);
INSERT INTO sales.customers VALUES (1, 'Mona', 'East'), (2, 'Karim', 'West'), (3, 'Salma', 'East'), (4, 'Omar', 'Center');
INSERT INTO sales.branches VALUES (1, 'Tanta'), (2, 'Alex');
INSERT INTO sales.orders VALUES (1, 1, 1, '2026-11-05', NULL, NULL, 20.00), (4, 3, 2, '2026-11-28', NULL, NULL, 25.00), (6, 4, 1, '2026-12-03', NULL, NULL, 20.00),
    (8, NULL, 2, '2026-12-10', NULL, NULL, 0.00), (9, 3, 1, '2026-12-15', NULL, NULL, 20.00), (10, 4, 1, '2026-12-18', NULL, NULL, 20.00);
CREATE SCHEMA returned;
CREATE TABLE returned.reasons (reason_id integer PRIMARY KEY, reason text NOT NULL);
CREATE TABLE returned.slips (slip_id integer PRIMARY KEY, order_id integer NOT NULL, returned_on date NOT NULL, reason_id integer, pickup_fee numeric(10,2) NOT NULL);
CREATE TABLE returned.lines (slip_id integer, product_id integer, quantity integer NOT NULL, amount numeric(10,2) NOT NULL, PRIMARY KEY (slip_id, product_id));
INSERT INTO returned.reasons VALUES (1, 'Damaged'), (2, 'Wrong item'), (3, 'Changed mind');
INSERT INTO returned.slips VALUES (1, 1, '2026-11-09', 1, 15.00), (2, 4, '2026-12-02', 2, 20.00), (3, 6, '2026-12-07', NULL, 15.00), (4, 8, '2026-12-12', 1, 0.00), (5, 9, '2026-12-20', 3, 15.00);
INSERT INTO returned.lines VALUES (1, 3, 1, 75.00), (1, 4, 1, 20.00), (2, 2, 2, 36.00), (3, 1, 1, 32.00), (3, 2, 1, 18.00), (3, 3, 1, 78.00), (4, 1, 1, 32.00), (5, 3, 1, 78.00);
"""
MART = """
CREATE SCHEMA mart;
CREATE TABLE mart.dim_day (day date PRIMARY KEY, month text NOT NULL, weekday text NOT NULL);
INSERT INTO mart.dim_day SELECT day, to_char(day, 'YYYY-MM'), trim(to_char(day, 'Day')) FROM generate_series('2026-10-01'::date, '2027-03-31', '1 day') AS day;
CREATE TABLE mart.dim_customer (customer_key integer GENERATED ALWAYS AS IDENTITY (START WITH 41) PRIMARY KEY, customer_id integer NOT NULL UNIQUE, customer text NOT NULL, area text NOT NULL);
INSERT INTO mart.dim_customer (customer_id, customer, area) VALUES (0, 'Walk-in', 'Unknown');
INSERT INTO mart.dim_customer (customer_id, customer, area) SELECT customer_id, name, area FROM sales.customers ORDER BY customer_id;
CREATE TABLE mart.dim_branch (branch_key integer GENERATED ALWAYS AS IDENTITY (START WITH 21) PRIMARY KEY, branch_id integer NOT NULL UNIQUE, branch text NOT NULL);
INSERT INTO mart.dim_branch (branch_id, branch) SELECT branch_id, name FROM sales.branches ORDER BY branch_id;
CREATE TABLE mart.dim_product (product_key integer GENERATED ALWAYS AS IDENTITY (START WITH 31) PRIMARY KEY, product_id integer NOT NULL UNIQUE, product text NOT NULL,
    unit text NOT NULL, category text NOT NULL, department text NOT NULL);
INSERT INTO mart.dim_product (product_id, product, unit, category, department) SELECT p.product_id, p.name, p.unit, c.name, d.name FROM sales.products AS p
    JOIN sales.categories AS c ON c.category_id = p.category_id JOIN sales.departments AS d ON d.department_id = c.department_id ORDER BY p.product_id;
"""
LATER = """
INSERT INTO returned.reasons VALUES (4, 'Too late');
INSERT INTO returned.slips VALUES (6, 10, '2027-01-04', 4, 25.00), (7, 1, '2026-11-30', NULL, 15.00);
INSERT INTO returned.lines VALUES (6, 2, 5, 90.00), (7, 1, 2, 60.00), (7, 4, 1, 20.00);
UPDATE returned.slips SET pickup_fee = 30.00 WHERE slip_id = 2;
"""
FACTS = {
    "dim_reason": ("reason_key", "reason_id", "reason"),
    "fact_returns": ("slip_id", "product_key", "day", "customer_key", "branch_key", "reason_key", "quantity", "amount"),
    "fact_pickups": ("slip_id", "day", "customer_key", "branch_key", "reason_key", "pickup_fee"),
}
KEYS = {"fact_returns": ["slip_id", "product_key"], "fact_pickups": ["slip_id"]}
MEASURES = {"fact_returns": ["quantity", "amount"], "fact_pickups": ["pickup_fee"]}
RIGHT = {
    "fact_returns": """SELECT l.slip_id, p.name, s.returned_on, coalesce(o.customer_id, 0), o.branch_id, coalesce(r.reason, 'Not written'), l.quantity, l.amount
        FROM returned.lines AS l JOIN returned.slips AS s USING (slip_id) JOIN sales.orders AS o USING (order_id) JOIN sales.products AS p USING (product_id)
        LEFT JOIN returned.reasons AS r USING (reason_id) ORDER BY 1, 2""",
    "fact_pickups": """SELECT s.slip_id, s.returned_on, coalesce(o.customer_id, 0), o.branch_id, coalesce(r.reason, 'Not written'), s.pickup_fee
        FROM returned.slips AS s JOIN sales.orders AS o USING (order_id) LEFT JOIN returned.reasons AS r USING (reason_id) ORDER BY 1""",
}
YOURS = {
    "fact_returns": """SELECT f.slip_id, p.product, f.day, c.customer_id, b.branch_id, r.reason, f.quantity, f.amount FROM mart.fact_returns AS f
        LEFT JOIN mart.dim_product AS p USING (product_key) LEFT JOIN mart.dim_customer AS c USING (customer_key) LEFT JOIN mart.dim_branch AS b USING (branch_key)
        LEFT JOIN mart.dim_reason AS r USING (reason_key) ORDER BY 1, 2""",
    "fact_pickups": """SELECT f.slip_id, f.day, c.customer_id, b.branch_id, r.reason, f.pickup_fee FROM mart.fact_pickups AS f
        LEFT JOIN mart.dim_customer AS c USING (customer_key) LEFT JOIN mart.dim_branch AS b USING (branch_key) LEFT JOIN mart.dim_reason AS r USING (reason_key) ORDER BY 1""",
}
# Part two: other numbers. Each branch counts its stock on its own days, and some months and categories have one side only.
OTHER = """
CREATE TABLE mart.fact_sales (order_id integer, product_key integer, day date, customer_key integer, branch_key integer, quantity integer, amount numeric(10,2), PRIMARY KEY (order_id, product_key));
CREATE TABLE mart.fact_buys (buy_id integer, product_key integer, day date, branch_key integer, quantity integer, amount numeric(10,2), PRIMARY KEY (buy_id, product_key));
CREATE TABLE mart.fact_stock (day date, branch_key integer, product_key integer, on_hand integer, PRIMARY KEY (day, branch_key, product_key));
INSERT INTO mart.fact_sales VALUES (1, 31, '2026-11-05', 42, 21, 5, 150.00), (1, 33, '2026-11-05', 42, 21, 2, 150.00), (2, 31, '2026-11-12', 43, 22, 10, 300.00),
    (3, 32, '2026-11-20', 41, 21, 2, 36.00), (4, 31, '2026-12-01', 42, 21, 4, 128.00), (4, 35, '2026-12-01', 42, 21, 2, 30.00), (5, 32, '2026-12-03', 45, 21, 2, 36.00),
    (6, 31, '2026-12-03', 45, 22, 3, 96.00), (7, 34, '2027-01-08', 43, 22, 3, 60.00);
INSERT INTO mart.fact_buys VALUES (1, 31, '2026-10-28', 21, 40, 880.00), (2, 31, '2026-11-10', 22, 30, 660.00), (2, 32, '2026-11-10', 22, 10, 130.00),
    (3, 31, '2026-12-02', 21, 20, 480.00), (3, 34, '2026-12-02', 21, 30, 420.00), (4, 32, '2026-12-09', 22, 25, 325.00), (5, 31, '2026-12-09', 21, 5, 120.00);
INSERT INTO mart.fact_stock VALUES ('2026-11-15', 21, 31, 34), ('2026-11-15', 21, 33, 8), ('2026-11-30', 21, 31, 30), ('2026-11-30', 21, 33, 0),
    ('2026-11-12', 22, 31, 25), ('2026-11-28', 22, 31, 18), ('2026-12-10', 21, 31, 42), ('2026-12-20', 21, 31, 35), ('2026-12-20', 21, 33, 4),
    ('2026-12-18', 22, 31, 13), ('2026-12-04', 22, 34, 9), ('2027-01-02', 22, 31, 11);
"""
KINDS = {"amount of a sale": "additive", "delivery fee of an order": "additive", "stock on hand": "semi-additive", "price of one unit": "non-additive",
         "profit in percent": "non-additive", "money in the drawer at closing time": "semi-additive", "different customers of a day": "non-additive",
         "cost of a purchase": "additive"}
BECAUSE = {
    "stock on hand": "Two branches: yes. Two days: the same bag is counted twice",
    "money in the drawer at closing time": "Two drawers: yes. Two evenings: the same money is counted twice",
    "price of one unit": "30 and 75 are not 105 of anything",
    "profit in percent": "10 percent and 20 percent are not 30 percent. Add the parts, and divide at the end",
    "different customers of a day": "Mona came on Monday and on Tuesday, and she is still one customer",
}
ANSWERS = {
    "closing.sql": [["month", "product", "on_hand"], ["2026-11", "Oil", "0"], ["2026-11", "Rice", "48"], ["2026-12", "Oil", "4"], ["2026-12", "Rice", "48"], ["2026-12", "Tea", "9"], ["2027-01", "Rice", "11"]],
    "compare.sql": [["month", "category", "sold", "bought"], ["2026-10", "Grains", "0", "880.00"], ["2026-11", "Grains", "486.00", "790.00"], ["2026-11", "Oils", "150.00", "0"],
                    ["2026-12", "Cleaning", "30.00", "0"], ["2026-12", "Drinks", "0", "420.00"], ["2026-12", "Grains", "260.00", "925.00"], ["2027-01", "Drinks", "60.00", "0"]],
}
MORE = {
    "closing.sql": ("on_hand", "Take the last count of the month for each branch, and add the branches only"),
    "compare.sql": ("bought", "Rows of one fact met many rows of the other. Add each fact up alone first, and join after that"),
}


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
    code, screen, errors = psql(HOUSE, "-q", "--csv", "-t", "-v", "ON_ERROR_STOP=1", "-f", "-", given=text)
    if code:
        raise RuntimeError(error(errors))
    return [row for row in csv.reader(io.StringIO(screen)) if row]


def run(name):
    """Runs one of your files, as you do, and gives the rows that it shows."""
    if not Path(name).exists():
        raise RuntimeError("There is no such file here")
    for one in re.findall(r"^\s*\\\S+", Path(name).read_text(encoding="utf-8", errors="replace"), re.MULTILINE):
        if one.strip() != r"\echo":
            raise RuntimeError(f"Expected : SQL only, and not {one.strip()}")
    code, screen, errors = psql(HOUSE, "-q", "--csv", "-f", name)
    if code or "ERROR" in errors or "error:" in errors:
        raise RuntimeError(error(errors))
    return [row for row in csv.reader(io.StringIO(screen)) if row]


def number(text):
    try:
        return Decimal(text)
    except InvalidOperation:
        return text


def plain(rows):
    return [[number(cell) for cell in row] for row in rows]


def line(row):
    return " | ".join(cell or "NULL" for cell in row)


def table(name, columns):
    """A CSV file of yours, as rows."""
    if not Path(name).exists():
        raise RuntimeError("There is no such file here")
    rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(Path(name).read_text(encoding="utf-8", errors="replace"))) if any(cell.strip() for cell in row)]
    if not rows or rows[0] != columns:
        raise RuntimeError(f"Expected : {','.join(columns)} in the first line")
    for row in rows[1:]:
        if len(row) != len(columns):
            raise RuntimeError(f"Expected : {len(columns)} columns in the line {','.join(row)}")
    return rows[1:]


def grains():
    """The two lines of grain.csv: key and measures."""
    rows = {row[0]: row[1:] for row in table("grain.csv", ["fact", "one_row_is", "key", "measures"])}
    for name in KEYS:
        if name not in rows:
            raise RuntimeError(f"There is no line for {name}")
        if len(rows[name][0].split()) < 2:
            raise RuntimeError(f"{name}: one_row_is does not say what one row is")
    return {name: (rows[name][1].split(), rows[name][2].split()) for name in KEYS}


def look_grain():
    found = grains()
    for name, right in KEYS.items():
        if sorted(found[name][0]) != sorted(right):
            what = "one product in one slip" if name == "fact_returns" else "one slip"
            return [f"{name}, key : Expected {' '.join(right)}. Found {' '.join(found[name][0]) or '(nothing)'}", f"The question needs {what} in each row"]
    return []


def git(*words):
    done = subprocess.run(["git", *words], capture_output=True, encoding="utf-8", errors="replace")
    return done.returncode, done.stdout.split()


def look_order():
    """The commit that brought the grain has to be older than the one that brought the tables."""
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    tables = git("log", "-1", "--diff-filter=A", "--format=%H", "--", "returns.sql")[1]
    if not tables:
        return ["returns.sql is not committed"]
    for name in KEYS:
        lines = git("log", "--reverse", f"-S{name},", "--format=%H", "--", "grain.csv")[1]
        if not lines:
            return [f"The line of {name} is not committed"]
        if lines[0] == tables[0] or git("merge-base", "--is-ancestor", lines[0], tables[0])[0]:
            return [f"The line of {name} did not come before returns.sql", "To put it right: git rm --cached returns.sql, commit, and then add and commit returns.sql again"]
    return []


def look_tables():
    run("returns.sql")
    found = {}
    for name, column in ours("SELECT c.relname, a.attname FROM pg_class AS c JOIN pg_attribute AS a ON a.attrelid = c.oid WHERE c.relnamespace = 'mart'::regnamespace "
                             "AND c.relkind IN ('r', 'p') AND a.attnum > 0 AND NOT a.attisdropped ORDER BY c.oid, a.attnum"):
        found.setdefault(name, []).append(column)
    problems = [f"There is no mart.{name}" for name in FACTS if name not in found]
    problems += [f"{name} has no {column}" for name in FACTS if name in found for column in FACTS[name] if column not in found[name]]
    return problems, found


def look_star():
    problems, found = look_tables()
    if problems:
        return problems
    if "pickup_fee" in found["fact_returns"]:
        ((one,),), ((two,),) = ours("SELECT sum(pickup_fee) FROM mart.fact_returns"), ours("SELECT sum(pickup_fee) FROM returned.slips")
        return [f"fact_returns has pickup_fee. Added up it is {one or 'nothing'}, and the slips say {two}", "One row is one product, and the fee belongs to the whole slip"]
    for name in FACTS:
        for column in found[name]:
            if column not in FACTS[name]:
                return [f"{name} has {column}, and it does not fit the grain"]
    planned = grains()
    for name, right in KEYS.items():
        key = [row[0] for row in ours("SELECT a.attname FROM pg_index AS i JOIN pg_attribute AS a ON a.attrelid = i.indrelid AND a.attnum = ANY (i.indkey) "
                                      f"WHERE i.indisprimary AND i.indrelid = 'mart.{name}'::regclass ORDER BY a.attnum")]
        if sorted(key) != sorted(right):
            return [f"{name}, PRIMARY KEY: Expected {' '.join(right)}. Found {' '.join(key) or 'none'}", "The key is what keeps the promise of grain.csv"]
        if sorted(planned[name][1]) != sorted(MEASURES[name]):
            return [f"{name}, measures in grain.csv: Expected {' '.join(MEASURES[name])}. Found {' '.join(planned[name][1]) or '(nothing)'}"]
        arms = {tuple(row) for row in ours("SELECT a.attname, k.confrelid::regclass FROM pg_constraint AS k JOIN pg_attribute AS a ON a.attrelid = k.conrelid AND a.attnum = k.conkey[1] "
                                           f"WHERE k.contype = 'f' AND k.conrelid = 'mart.{name}'::regclass")}
        for column in FACTS[name]:
            home = "mart.dim_day" if column == "day" else "mart.dim_" + column.removesuffix("_key")
            if (column == "day" or column.endswith("_key")) and (column, home) not in arms:
                return [f"{name}: {column} has no foreign key to {home}"]
    return []


def look_rows():
    """Each row and each pound, with the names in place of the keys."""
    for name, question in RIGHT.items():
        right, found = plain(ours(question)), plain(ours(YOURS[name]))
        if right == found:
            continue
        lost, extra = [row for row in right if row not in found], [row for row in found if row not in right]
        problems = [f"{name}: Expected {len(right)} rows. Found {len(found)}"]
        problems += [f"Expected : {line(list(map(str, row)))}" for row in lost[:1]] + [f"Found    : {line([str(cell) for cell in row])}" for row in extra[:1]]
        was, now = (sum(row[-1] for row in rows if isinstance(row[-1], Decimal)) for rows in (right, found))
        if was != now:
            problems.append(f"The slips say {was} in all, and {name} says {now}")
        return problems
    return []


def look_again():
    before = ours("SELECT count(*) FROM mart.dim_customer UNION ALL SELECT count(*) FROM mart.dim_product")
    run("returns.sql")
    problems = look_rows()
    if problems:
        return ["returns.sql ran twice", *problems]
    ours(LATER)
    run("returns.sql")
    problems = look_rows()
    if problems:
        return ["Two more slips came, one with a new reason, and returns.sql ran again", *problems]
    if ours("SELECT count(*) FROM mart.dim_customer UNION ALL SELECT count(*) FROM mart.dim_product") != before:
        return ["The dimensions that were in mart already have changed"]
    return []


def look_measures():
    rows = {row[0]: row[1].lower() for row in table("measures.csv", ["measure", "kind"])}
    problems = []
    for name, right in KINDS.items():
        found = rows.get(name, "")
        if found not in ("additive", "semi-additive", "non-additive"):
            problems.append(f"{name}: Expected additive, semi-additive or non-additive. Found {found or '(nothing)'}")
        elif found != right:
            problems += [f"{name}: it is not {found}", BECAUSE.get(name, "Ask: may I add it over days, over branches and over products?")]
    return problems


def look_answer(name):
    right, found = ANSWERS[name], run(name)
    if not found or found[0] != right[0]:
        return [f"Expected : {line(right[0])}", f"Found    : {line(found[0]) if found else '(nothing)'}"]
    if plain(right) == plain(found):
        return []
    if sorted(map(str, plain(right))) == sorted(map(str, plain(found))):
        return [f"The rows are right, and their order is not. Expected : by {right[0][0]} and {right[0][1]}"]
    names = [row[:2] for row in found[1:]]
    for row in right[1:]:
        if names.count(row[:2]) != 1:
            return [f"Expected : {line(row)}", f"Found    : {names.count(row[:2])} rows for {line(row[:2])}"]
        other = next(one for one in found[1:] if one[:2] == row[:2])
        if plain([row]) != plain([other]):
            problems = [f"Expected : {line(row)}", f"Found    : {line(other)}"]
            if any(isinstance(b, Decimal) and b > a for a, b in zip(plain([row])[0][2:], plain([other])[0][2:])):
                problems.append(MORE[name][1])
            return problems
    extra = next(row for row in found[1:] if row[:2] not in [one[:2] for one in right])
    return [f"Expected : {len(right) - 1} rows. Found {len(found) - 1}", f"Not asked: {line(extra)}"]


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


reader = argparse.ArgumentParser(prog="check_star.py", description="Check the stars of lecture twenty-six")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("draw_star.py").exists():
    print("NOT READY: this is not shop-star. Check pwd.")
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
    ours(SHOP + MART)
    if part == 1:
        look((("grain.csv", look_grain), ("grain came first", look_order)), False)
        look((("returns.sql", look_star), ("rows and pounds", look_rows), ("run it again", look_again)), True)
    else:
        ours(OTHER)
        look((("measures.csv", look_measures), ("closing.sql", lambda: look_answer("closing.sql")), ("compare.sql", lambda: look_answer("compare.sql"))), False)
finally:
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {HOUSE} WITH (FORCE)")
show("Git", saved())
finish()
