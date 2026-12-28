# Checks the totals of lecture twenty. Run it from inside shop-totals, after source ../../17/shop-db/pg.env:
#   python ../check_totals.py --part 1
#   python ../check_totals.py --part 2
# It connects to PostgreSQL with psql, as you do. It runs YOUR files on the database shop, and again on a new
# database with other rows, which it removes at the end. It compares the columns, the row count and the numbers, in order.
# Your files may only read: a file that tries to change a table is stopped. Screen output is ASCII only.
import argparse
import csv
import io
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

TRY = f"check_totals_{os.getpid()}"
CUSTOMERS = "SELECT customer_id, name, card, joined_on FROM sales.customers ORDER BY customer_id"
ORDERS = "SELECT order_id, customer_id, ordered_on, amount, paid FROM sales.orders ORDER BY order_id"
PAYMENTS = "SELECT payment_id, order_id, paid_on, amount FROM sales.payments ORDER BY payment_id"
LINES = "SELECT line_id, order_id, product, region, amount FROM sales.lines ORDER BY line_id"
# The same tables, with rows that you have not seen.
OTHER = """
CREATE SCHEMA sales;
CREATE TABLE sales.customers (customer_id integer PRIMARY KEY, name text NOT NULL, card text UNIQUE, joined_on date NOT NULL);
CREATE TABLE sales.orders (order_id integer PRIMARY KEY, customer_id integer NOT NULL REFERENCES sales.customers,
    ordered_on date NOT NULL, amount numeric(10,2) NOT NULL CHECK (amount > 0), paid boolean NOT NULL DEFAULT false);
CREATE TABLE sales.payments (payment_id integer PRIMARY KEY, order_id integer, paid_on date NOT NULL,
    amount numeric(10,2) NOT NULL CHECK (amount > 0));
CREATE TABLE sales.lines (line_id integer PRIMARY KEY, order_id integer NOT NULL, product text NOT NULL, region text,
    amount numeric(10,2) NOT NULL CHECK (amount > 0));
INSERT INTO sales.customers (customer_id, name, card, joined_on) VALUES
    (9, 'Tarek', NULL, '2026-10-01'), (3, 'Dina', '00140', '2026-10-02'), (4, 'Sami', '00017', '2026-10-03'),
    (5, 'Rana', NULL, '2026-10-04'), (6, 'Adel', '0009', '2026-10-05'), (7, 'Sami', '01200', '2026-10-06'),
    (1, 'Ziad', NULL, '2026-10-07');
INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount, paid) VALUES
    (31, 4, '2026-12-08', 250.00, false), (32, 7, '2026-12-20', 250.00, false), (22, 3, '2026-12-01', 90.00, true),
    (23, 3, '2026-12-10', 300.00, false), (24, 6, '2026-11-30', 500.00, true), (25, 6, '2026-12-15', 200.00, false),
    (26, 6, '2027-01-02', 200.00, false), (27, 3, '2026-12-08', 45.00, true), (28, 5, '2027-01-02', 900.00, false),
    (29, 3, '2026-12-12', 99.99, false), (30, 5, '2026-10-20', 50.00, false);
INSERT INTO sales.payments (payment_id, order_id, paid_on, amount) VALUES
    (4, NULL, '2026-12-12', 45.00), (1, 22, '2026-12-01', 90.00), (2, 23, '2026-12-11', 100.00),
    (3, 23, '2026-12-11', 100.00), (5, 77, '2026-12-13', 500.00), (6, 24, '2026-12-01', 250.00),
    (7, 24, '2026-12-01', 250.00), (8, 28, '2027-01-03', 950.00);
INSERT INTO sales.lines (line_id, order_id, product, region, amount) VALUES
    (1, 31, 'Rice', 'Alex', 250.00), (2, 32, 'Soap', NULL, 250.00), (3, 22, 'Tea', 'Cairo', 90.00),
    (4, 23, 'Rice', 'Cairo', 300.00), (5, 24, 'Oil', NULL, 500.00), (6, 25, 'Soap', 'Alex', 200.00),
    (7, 26, 'Soap', 'Alex', 200.00), (8, 27, 'Tea', 'Cairo', 45.00), (9, 28, 'Rice', 'Tanta', 900.00),
    (10, 29, 'Oil', 'Tanta', 99.99), (11, 30, 'Tea', 'Alex', 50.00);
"""
# What each answer looks like: the columns, the rows on shop, and the rows on the other tables.
PART_ONE = {
    "months.sql": ("month,orders,total,average,smallest,biggest",
        "2026-11,1,510.00,510.00,510.00,510.00/2026-12,11,3859.00,350.82,45.00,1250.00",
        "2026-10,1,50.00,50.00,50.00,50.00/2026-11,1,500.00,500.00,500.00,500.00/"
        "2026-12,7,1234.99,176.43,45.00,300.00/2027-01,2,1100.00,550.00,200.00,900.00"),
    "month_paid.sql": ("month,paid,orders,total",
        "2026-11,t,1,510.00/2026-12,f,5,1659.50/2026-12,t,6,2199.50",
        "2026-10,f,1,50.00/2026-11,t,1,500.00/2026-12,f,5,1099.99/2026-12,t,2,135.00/2027-01,f,2,1100.00"),
    "customer_totals.sql": ("customer_id,name,orders,total",
        "1,Mona,3,669.50/2,Karim,3,1050.00/3,Salma,2,120.00/4,Omar,2,1950.00/5,nour,1,99.50/6,Hany ,0,0/"
        "7,Laila,1,480.00/8,Omar,0,0",
        "1,Ziad,0,0/3,Dina,4,534.99/4,Sami,1,250.00/5,Rana,2,950.00/6,Adel,3,900.00/7,Sami,1,250.00/9,Tarek,0,0"),
    "buyers.sql": ("month,buyers",
        "2026-11,1/2026-12,6",
        "2026-10,1/2026-11,1/2026-12,4/2027-01,2"),
    "to_call.sql": ("name,orders,owed",
        "Karim,2,540.00/Mona,2,419.50",
        "Rana,2,950.00/Adel,2,400.00"),
}
PART_TWO = {
    "over_average.sql": ("order_id,amount",
        "3,480.00/5,1250.00/7,480.00/10,700.00/12,510.00",
        "23,300.00/24,500.00/28,900.00/31,250.00/32,250.00"),
    "not_paid.sql": ("order_id,amount",
        "2,99.50/3,480.00/6,60.00/8,320.00/11,45.00",
        "25,200.00/26,200.00/27,45.00/29,99.99/30,50.00/31,250.00/32,250.00"),
    "still_owed.sql": ("order_id,amount,received,left_to_pay",
        "2,99.50,0,99.50/3,480.00,0,480.00/6,60.00,0,60.00/8,320.00,0,320.00/10,700.00,300.00,400.00/"
        "11,45.00,0,45.00",
        "23,300.00,200.00,100.00/25,200.00,0,200.00/26,200.00,0,200.00/27,45.00,0,45.00/29,99.99,0,99.99/"
        "30,50.00,0,50.00/31,250.00,0,250.00/32,250.00,0,250.00"),
    "shares.sql": ("product,total,share",
        "Rice,2580.00,59.1/Oil,1200.00,27.5/Tea,589.00,13.5",
        "Rice,1450.00,50.3/Soap,650.00,22.5/Oil,599.99,20.8/Tea,185.00,6.4"),
    "report.sql": ("month,product,region,total",
        "2026-12,Rice,Alex,1350.00/2026-12,Oil,Cairo,670.00/2026-12,Rice,unknown,480.00/2026-12,Oil,Alex,350.00",
        "2026-11,Oil,unknown,500.00/2026-12,Rice,Cairo,300.00/2027-01,Rice,Tanta,900.00"),
}
# The rows that lectures eighteen, nineteen and twenty put in shop.
SHOP = {
    CUSTOMERS: "1,Mona,00017,2026-11-02/2,Karim,00023,2026-11-15/3,Salma,NULL,2026-12-01/4,Omar,00031,2026-12-03/"
        "5,nour,00042,2026-12-04/6,Hany ,NULL,2026-12-06/7,Laila,00058,2026-12-10/8,Omar,00064,2026-12-14",
    ORDERS: "1,1,2026-12-01,250.00,t/2,1,2026-12-05,99.50,f/3,2,2026-12-07,480.00,f/4,3,2026-12-09,75.00,t/"
        "5,4,2026-12-09,1250.00,t/6,2,2026-12-11,60.00,f/7,7,2026-12-12,480.00,t/8,1,2026-12-14,320.00,f/"
        "9,5,2026-12-15,99.50,t/10,4,2026-12-16,700.00,f/11,3,2026-12-18,45.00,t/12,2,2026-11-28,510.00,t",
    PAYMENTS: "1,12,2026-11-29,510.00/2,1,2026-12-02,250.00/3,4,2026-12-09,75.00/4,5,2026-12-10,625.00/"
        "5,5,2026-12-10,625.00/6,7,2026-12-13,480.00/7,9,2026-12-15,99.50/8,99,2026-12-16,60.00/"
        "9,NULL,2026-12-17,320.00/10,10,2026-12-17,300.00",
    LINES: "1,1,Rice,Cairo,150.00/2,1,Oil,Cairo,100.00/3,2,Tea,Cairo,99.50/4,3,Rice,Tanta,300.00/5,3,Oil,Tanta,180.00/"
        "6,4,Tea,Alex,75.00/7,5,Rice,Alex,900.00/8,5,Oil,Alex,350.00/9,6,Tea,Tanta,60.00/10,7,Rice,NULL,480.00/"
        "11,8,Oil,Cairo,320.00/12,9,Tea,NULL,99.50/13,10,Rice,Alex,450.00/14,10,Oil,Cairo,250.00/15,11,Tea,Alex,45.00/"
        "16,12,Rice,Tanta,300.00/17,12,Tea,Tanta,210.00",
}
not_ready = []


def show(name, problems, more=""):
    print(f"{'WRONG' if problems else 'OK':<8} {name:<20} {more}".rstrip(), flush=True)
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


def psql(database, *words, read_only=False, given=None):
    """Run psql once. It never asks for a password: it takes the one from pg.env."""
    settings = os.environ | {"PGDATABASE": database, "PGCLIENTENCODING": "UTF8", "PGCONNECT_TIMEOUT": "10"}
    if read_only:
        settings["PGOPTIONS"] = "-c default_transaction_read_only=on"
    command = [PSQL, "-X", "-w", "-v", "ON_ERROR_STOP=1", *words]
    try:
        done = subprocess.run(command, env=settings, input=given or "", capture_output=True,
                              encoding="utf-8", errors="replace", timeout=60)
        return done.returncode, done.stdout, done.stderr
    except subprocess.TimeoutExpired:
        return 3, "", "ERROR: still running after 60 seconds"


def error(text):
    """The line that says what went wrong."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    line = next((line for line in lines if "ERROR" in line or "FATAL" in line or "failed" in line), lines[0] if lines else "(nothing)")
    return line.rpartition(" failed: ")[2]


def answer(database, *words):
    """The names of the columns and the rows. A value that is not known comes back as NULL."""
    code, screen, errors = psql(database, "--csv", "-P", "null=NULL", *words, read_only=True)
    if code:
        return None, None, error(errors)
    rows = [row for row in csv.reader(io.StringIO(screen)) if row]
    return (rows[0], rows[1:], "") if rows else ([], [], "")


def line(row):
    return " | ".join(row)


def many(rows):
    return f"{len(rows)} row{'' if len(rows) == 1 else 's'}"


def cut(text):
    return [row.split(",") for row in text.split("/")]


def plain(row):
    """120 and 120.00 are the same number. 364.08 and 364.0833 are not."""
    return [str(float(value)) if re.fullmatch(r"-?\d+(\.\d+)?", value) else value for value in row]


def compare(names, rows, right_names, right_rows):
    """The first thing that is not as expected: the columns, then the row count, then the rows."""
    if names != right_names:
        return [f"Expected columns : {line(right_names)}", f"Found columns    : {line(names) or '(nothing)'}"]
    if len(rows) != len(right_rows):
        found, wanted = [plain(row) for row in rows], [plain(row) for row in right_rows]
        lost = next((row for row in right_rows if found.count(plain(row)) < wanted.count(plain(row))), None)
        extra = next((row for row in rows if found.count(plain(row)) > wanted.count(plain(row))), None)
        problems = [f"Expected : {many(right_rows)}", f"Found    : {many(rows)}"]
        if lost:
            problems.append(f"Missing  : {line(lost)}")
        elif extra:
            problems.append(f"Extra    : {line(extra)}")
        return problems
    for place, (row, right) in enumerate(zip(rows, right_rows), 1):
        if plain(row) != plain(right):
            return [f"The row count is right: {len(rows)}", f"Expected row {place} : {line(right)}", f"Found row {place}    : {line(row)}"]
    return []


def check(name, right_names, on_shop, on_other):
    """One file, on shop and on the other rows."""
    text = Path(name).read_text(encoding="utf-8", errors="replace")
    bare = re.sub(r"--[^\n]*", "", text).strip().rstrip(";")
    if ";" in bare:
        return ["Expected : one query in the file"], ""
    more = ""
    # A CTE is a name that comes before AS and an open bracket. It is used where the name follows FROM or JOIN.
    begins = r"(?:\bWITH(?:\s+RECURSIVE)?|,)\s*(\w+)\s*(?:\([^()]*\)\s*)?AS\s*(?:(?:NOT\s+)?MATERIALIZED\s*)?\("
    steps = re.findall(begins, bare, re.IGNORECASE)
    twice = any(len(re.findall(rf"(?:FROM|JOIN|,)\s*{step}\b(?!\s*\.)(?!\s*AS\s*\()", bare, re.IGNORECASE)) >= 2 for step in steps)
    for database, right, where in (("shop", on_shop, ""), (TRY, on_other, "It is right on shop, and wrong on other rows")):
        names, rows, problem = answer(database, "-f", name)
        if problem:
            return [problem], ""
        problems = compare(names, rows, right_names.split(","), cut(right))
        if problems:
            return ([where] if where else []) + problems, ""
        more = more or f"{many(rows)}, first: {line(rows[0])}"
    if name == "report.sql" and not twice:
        return ["The numbers are right", "Expected : one CTE that is used twice"], ""
    return [], more


def filled():
    """The rows that the pages use are in shop."""
    files = {CUSTOMERS: "../../18/shop-queries/fill.sql", ORDERS: "../../18/shop-queries/fill.sql",
             PAYMENTS: "../../19/shop-joins/payments.sql", LINES: "lines.sql"}
    for question in list(SHOP)[:2 * part]:
        _, rows, problem = answer("shop", "-c", question)
        if problem and question in (CUSTOMERS, ORDERS):
            return [problem, "Finish lectures seventeen, eighteen and nineteen first"]
        if problem or rows != cut(SHOP[question]):
            return ["The rows are not the rows of the lecture", f"Type psql -f {files[question]}, then ask again"]
    return []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    changed = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(changed)] if changed else []


reader = argparse.ArgumentParser(prog="check_totals.py", description="Check the totals of lecture twenty")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("lines.sql").exists():
    print("NOT READY: this is not shop-totals. Check pwd.")
    sys.exit(1)
PSQL = shutil.which("psql")
if not PSQL or not os.environ.get("PGPASSWORD"):
    print("NOT READY: this window does not know PostgreSQL. Type source ../../17/shop-db/pg.env, then ask again.")
    sys.exit(1)

_, version, problem = answer("postgres", "-c", "SHOW server_version")
if problem:
    show("PostgreSQL", [problem])
    finish()
show("PostgreSQL", [], version[0][0].split()[0])
show("the rows of shop", filled())
if not_ready:
    finish()

try:
    code, _, errors = psql("postgres", "-c", f"CREATE DATABASE {TRY}")
    if not code:
        code, _, errors = psql(TRY, "-q", "-f", "-", given=OTHER)
    if code:
        show("other rows", [error(errors)])
        finish()
    for name, right in (PART_ONE if part == 1 else PART_TWO).items():
        if Path(name).exists():
            show(name, *check(name, *right))
        else:
            show(name, ["There is no such file here"])
finally:
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {TRY} WITH (FORCE)")
if part == 2:
    show("Git", saved())
finish()
