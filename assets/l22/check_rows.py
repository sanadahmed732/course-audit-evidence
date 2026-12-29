# Checks the rows of lecture twenty-one. Run it from inside shop-rows, after source ../../17/shop-db/pg.env:
#   python ../check_rows.py --part 1
#   python ../check_rows.py --part 2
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

TRY = f"check_rows_{os.getpid()}"
CUSTOMERS = "SELECT customer_id, name, card, joined_on FROM sales.customers ORDER BY customer_id"
ORDERS = "SELECT order_id, customer_id, ordered_on, amount, paid FROM sales.orders ORDER BY order_id"
LINES = "SELECT line_id, order_id, product, region, amount FROM sales.lines ORDER BY line_id"
FEED = "SELECT line_id, payment_id, order_id, amount, sent_on FROM sales.feed ORDER BY line_id"
# The same tables, with rows that you have not seen.
OTHER = """
CREATE SCHEMA sales;
CREATE TABLE sales.customers (customer_id integer PRIMARY KEY, name text NOT NULL, card text UNIQUE, joined_on date NOT NULL);
CREATE TABLE sales.orders (order_id integer PRIMARY KEY, customer_id integer NOT NULL REFERENCES sales.customers,
    ordered_on date NOT NULL, amount numeric(10,2) NOT NULL CHECK (amount > 0), paid boolean NOT NULL DEFAULT false);
CREATE TABLE sales.lines (line_id integer PRIMARY KEY, order_id integer NOT NULL, product text NOT NULL, region text,
    amount numeric(10,2) NOT NULL CHECK (amount > 0));
CREATE TABLE sales.feed (line_id integer PRIMARY KEY, payment_id integer NOT NULL, order_id integer,
    amount numeric(10,2) NOT NULL CHECK (amount > 0), sent_on date NOT NULL);
INSERT INTO sales.customers (customer_id, name, card, joined_on) VALUES
    (9, 'Tarek', NULL, '2026-10-01'), (3, 'Dina', '00140', '2026-10-02'), (4, 'Sami', '00017', '2026-10-03'),
    (5, 'Rana', NULL, '2026-10-04'), (6, 'Adel', '0009', '2026-10-05'), (7, 'Sami', '01200', '2026-10-06'),
    (1, 'Ziad', NULL, '2026-10-07');
INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount, paid) VALUES
    (31, 4, '2026-12-08', 350.00, false), (32, 7, '2026-12-20', 500.00, false), (22, 3, '2026-12-01', 90.00, true),
    (33, 3, '2026-12-10', 90.00, false), (23, 3, '2026-12-10', 300.00, true), (24, 6, '2026-11-30', 500.00, true),
    (34, 6, '2027-01-02', 75.00, true), (25, 6, '2026-12-15', 200.00, false), (26, 6, '2027-01-02', 200.00, true),
    (27, 3, '2026-12-08', 45.00, true), (28, 5, '2027-01-02', 900.00, false), (29, 3, '2026-12-12', 99.99, false),
    (30, 5, '2026-10-20', 50.00, false);
INSERT INTO sales.lines (line_id, order_id, product, region, amount) VALUES
    (1, 31, 'Rice', 'Alex', 350.00), (2, 32, 'Soap', NULL, 500.00), (3, 22, 'Tea', 'Cairo', 90.00),
    (4, 23, 'Rice', 'Cairo', 300.00), (5, 24, 'Oil', NULL, 500.00), (6, 25, 'Soap', 'Alex', 200.00),
    (7, 26, 'Soap', 'Alex', 200.00), (8, 27, 'Tea', NULL, 45.00), (9, 28, 'Rice', 'Tanta', 900.00),
    (10, 29, 'Oil', 'Tanta', 99.99), (11, 30, 'Tea', 'Alex', 50.00), (12, 33, 'Oil', 'Cairo', 90.00),
    (13, 34, 'Tea', 'Alex', 75.00);
INSERT INTO sales.feed (line_id, payment_id, order_id, amount, sent_on) VALUES
    (1, 22, 23, 280.00, '2026-12-14'), (2, 24, NULL, 45.00, '2026-12-15'), (3, 21, 22, 90.00, '2026-12-02'),
    (4, 22, 23, 300.00, '2026-12-11'), (5, 21, 22, 95.00, '2026-12-02'), (6, 23, 77, 500.00, '2026-12-14'),
    (7, 25, 27, 45.00, '2026-12-15'), (8, 26, 27, 45.00, '2026-12-15'), (9, 23, 32, 500.00, '2026-12-20'),
    (10, 22, 23, 250.00, '2026-12-12');
"""
# What each answer looks like: the columns, the rows on shop, and the rows on the other tables.
PART_ONE = {
    "share.sql": ("order_id,customer_id,amount,share",
        "1,1,250.00,37.3/2,1,99.50,14.9/3,2,480.00,45.7/4,3,75.00,62.5/5,4,1250.00,64.1/6,2,60.00,5.7/"
        "7,7,480.00,100.0/8,1,320.00,47.8/9,5,99.50,100.0/10,4,700.00,35.9/11,3,45.00,37.5/12,2,510.00,48.6",
        "22,3,90.00,14.4/23,3,300.00,48.0/24,6,500.00,51.3/25,6,200.00,20.5/26,6,200.00,20.5/27,3,45.00,7.2/"
        "28,5,900.00,94.7/29,3,99.99,16.0/30,5,50.00,5.3/31,4,350.00,100.0/32,7,500.00,100.0/33,3,90.00,14.4/"
        "34,6,75.00,7.7"),
    "places.sql": ("line_id,product,amount,number,place,step",
        "8,Oil,350.00,1,1,1/11,Oil,320.00,2,2,2/14,Oil,250.00,3,3,3/5,Oil,180.00,4,4,4/2,Oil,100.00,5,5,5/"
        "7,Rice,900.00,1,1,1/10,Rice,480.00,2,2,2/13,Rice,450.00,3,3,3/4,Rice,300.00,4,4,4/16,Rice,300.00,5,4,4/"
        "1,Rice,150.00,6,6,5/17,Tea,210.00,1,1,1/3,Tea,99.50,2,2,2/12,Tea,99.50,3,2,2/6,Tea,75.00,4,4,3/"
        "9,Tea,60.00,5,5,4/15,Tea,45.00,6,6,5",
        "5,Oil,500.00,1,1,1/10,Oil,99.99,2,2,2/12,Oil,90.00,3,3,3/9,Rice,900.00,1,1,1/1,Rice,350.00,2,2,2/"
        "4,Rice,300.00,3,3,3/2,Soap,500.00,1,1,1/6,Soap,200.00,2,2,2/7,Soap,200.00,3,2,2/3,Tea,90.00,1,1,1/"
        "13,Tea,75.00,2,2,2/11,Tea,50.00,3,3,3/8,Tea,45.00,4,4,4"),
    "above.sql": ("order_id,name,amount,average",
        "1,Mona,250.00,223.17/3,Karim,480.00,350.00/4,Salma,75.00,60.00/5,Omar,1250.00,975.00/"
        "8,Mona,320.00,223.17/12,Karim,510.00,350.00",
        "23,Dina,300.00,125.00/24,Adel,500.00,243.75/28,Rana,900.00,475.00"),
    "paid.sql": ("customer_id,name,order_id,ordered_on,amount",
        "1,Mona,1,2026-12-01,250.00/2,Karim,12,2026-11-28,510.00/3,Salma,11,2026-12-18,45.00/"
        "4,Omar,5,2026-12-09,1250.00/5,nour,9,2026-12-15,99.50/7,Laila,7,2026-12-12,480.00",
        "3,Dina,23,2026-12-10,300.00/6,Adel,34,2027-01-02,75.00"),
    "top.sql": ("region,product,total,place",
        "Alex,Rice,1350.00,1/Alex,Oil,350.00,2/Cairo,Oil,670.00,1/Cairo,Rice,150.00,2/Tanta,Rice,600.00,1/"
        "Tanta,Tea,270.00,2/unknown,Rice,480.00,1/unknown,Tea,99.50,2",
        "Alex,Soap,400.00,1/Alex,Rice,350.00,2/Cairo,Rice,300.00,1/Cairo,Oil,90.00,2/Cairo,Tea,90.00,2/"
        "Tanta,Rice,900.00,1/Tanta,Oil,99.99,2/unknown,Oil,500.00,1/unknown,Soap,500.00,1"),
}
PART_TWO = {
    "clean.sql": ("payment_id,order_id,amount,times",
        "1,12,510.00,1/2,1,250.00,1/3,4,75.00,1/4,5,625.00,2/5,5,625.00,1/6,7,480.00,1/7,9,99.50,1/8,6,60.00,2/"
        "9,8,320.00,2/10,10,300.00,1",
        "21,22,95.00,2/22,23,280.00,3/23,32,500.00,2/24,NULL,45.00,1/25,27,45.00,1/26,27,45.00,1"),
    "days.sql": ("ordered_on,total,running,average",
        "2026-11-28,510.00,510.00,510.00/2026-12-01,250.00,760.00,380.00/2026-12-05,99.50,859.50,286.50/"
        "2026-12-07,480.00,1339.50,276.50/2026-12-09,1325.00,2664.50,634.83/2026-12-11,60.00,2724.50,621.67/"
        "2026-12-12,480.00,3204.50,621.67/2026-12-14,320.00,3524.50,286.67/2026-12-15,99.50,3624.00,299.83/"
        "2026-12-16,700.00,4324.00,373.17/2026-12-18,45.00,4369.00,281.50",
        "2026-10-20,50.00,50.00,50.00/2026-11-30,500.00,550.00,275.00/2026-12-01,90.00,640.00,213.33/"
        "2026-12-08,395.00,1035.00,328.33/2026-12-10,390.00,1425.00,291.67/2026-12-12,99.99,1524.99,295.00/"
        "2026-12-15,200.00,1724.99,230.00/2026-12-20,500.00,2224.99,266.66/2027-01-02,1175.00,3399.99,625.00"),
    "gaps.sql": ("customer_id,order_id,ordered_on,previous_on,days",
        "1,1,2026-12-01,NULL,NULL/1,2,2026-12-05,2026-12-01,4/1,8,2026-12-14,2026-12-05,9/"
        "2,12,2026-11-28,NULL,NULL/2,3,2026-12-07,2026-11-28,9/2,6,2026-12-11,2026-12-07,4/"
        "3,4,2026-12-09,NULL,NULL/3,11,2026-12-18,2026-12-09,9/4,5,2026-12-09,NULL,NULL/"
        "4,10,2026-12-16,2026-12-09,7/5,9,2026-12-15,NULL,NULL/7,7,2026-12-12,NULL,NULL",
        "3,22,2026-12-01,NULL,NULL/3,27,2026-12-08,2026-12-01,7/3,23,2026-12-10,2026-12-08,2/"
        "3,33,2026-12-10,2026-12-10,0/3,29,2026-12-12,2026-12-10,2/4,31,2026-12-08,NULL,NULL/"
        "5,30,2026-10-20,NULL,NULL/5,28,2027-01-02,2026-10-20,74/6,24,2026-11-30,NULL,NULL/"
        "6,25,2026-12-15,2026-11-30,15/6,26,2027-01-02,2026-12-15,18/6,34,2027-01-02,2027-01-02,0/"
        "7,32,2026-12-20,NULL,NULL"),
    "thirds.sql": ("customer_id,total,third",
        "4,1950.00,1/2,1050.00,1/1,669.50,2/7,480.00,2/3,120.00,3/5,99.50,3",
        "6,975.00,1/5,950.00,1/3,624.99,2/7,500.00,2/4,350.00,3"),
    "report.sql": ("name,order_id,ordered_on,amount,place,running,previous,next",
        "Mona,1,2026-12-01,250.00,2,250.00,NULL,99.50/Mona,2,2026-12-05,99.50,3,349.50,250.00,320.00/"
        "Mona,8,2026-12-14,320.00,1,669.50,99.50,NULL/Karim,12,2026-11-28,510.00,1,510.00,NULL,480.00/"
        "Karim,3,2026-12-07,480.00,2,990.00,510.00,60.00/Karim,6,2026-12-11,60.00,3,1050.00,480.00,NULL/"
        "Salma,4,2026-12-09,75.00,1,75.00,NULL,45.00/Salma,11,2026-12-18,45.00,2,120.00,75.00,NULL/"
        "Omar,5,2026-12-09,1250.00,1,1250.00,NULL,700.00/Omar,10,2026-12-16,700.00,2,1950.00,1250.00,NULL/"
        "nour,9,2026-12-15,99.50,1,99.50,NULL,NULL/Laila,7,2026-12-12,480.00,1,480.00,NULL,NULL",
        "Dina,22,2026-12-01,90.00,3,90.00,NULL,45.00/Dina,27,2026-12-08,45.00,5,135.00,90.00,300.00/"
        "Dina,23,2026-12-10,300.00,1,435.00,45.00,90.00/Dina,33,2026-12-10,90.00,3,525.00,300.00,99.99/"
        "Dina,29,2026-12-12,99.99,2,624.99,90.00,NULL/Sami,31,2026-12-08,350.00,1,350.00,NULL,NULL/"
        "Rana,30,2026-10-20,50.00,2,50.00,NULL,900.00/Rana,28,2027-01-02,900.00,1,950.00,50.00,NULL/"
        "Adel,24,2026-11-30,500.00,1,500.00,NULL,200.00/Adel,25,2026-12-15,200.00,2,700.00,500.00,200.00/"
        "Adel,26,2027-01-02,200.00,2,900.00,200.00,75.00/Adel,34,2027-01-02,75.00,4,975.00,200.00,NULL/"
        "Sami,32,2026-12-20,500.00,1,500.00,NULL,NULL"),
}
# The rows that lectures eighteen, twenty and twenty-one put in shop.
SHOP = {
    CUSTOMERS: "1,Mona,00017,2026-11-02/2,Karim,00023,2026-11-15/3,Salma,NULL,2026-12-01/4,Omar,00031,2026-12-03/"
        "5,nour,00042,2026-12-04/6,Hany ,NULL,2026-12-06/7,Laila,00058,2026-12-10/8,Omar,00064,2026-12-14",
    ORDERS: "1,1,2026-12-01,250.00,t/2,1,2026-12-05,99.50,f/3,2,2026-12-07,480.00,f/4,3,2026-12-09,75.00,t/"
        "5,4,2026-12-09,1250.00,t/6,2,2026-12-11,60.00,f/7,7,2026-12-12,480.00,t/8,1,2026-12-14,320.00,f/"
        "9,5,2026-12-15,99.50,t/10,4,2026-12-16,700.00,f/11,3,2026-12-18,45.00,t/12,2,2026-11-28,510.00,t",
    LINES: "1,1,Rice,Cairo,150.00/2,1,Oil,Cairo,100.00/3,2,Tea,Cairo,99.50/4,3,Rice,Tanta,300.00/5,3,Oil,Tanta,180.00/"
        "6,4,Tea,Alex,75.00/7,5,Rice,Alex,900.00/8,5,Oil,Alex,350.00/9,6,Tea,Tanta,60.00/10,7,Rice,NULL,480.00/"
        "11,8,Oil,Cairo,320.00/12,9,Tea,NULL,99.50/13,10,Rice,Alex,450.00/14,10,Oil,Cairo,250.00/15,11,Tea,Alex,45.00/"
        "16,12,Rice,Tanta,300.00/17,12,Tea,Tanta,210.00",
    FEED: "1,1,12,510.00,2026-12-18/2,2,1,250.00,2026-12-18/3,3,4,75.00,2026-12-18/4,4,5,625.00,2026-12-18/"
        "5,5,5,625.00,2026-12-18/6,6,7,480.00,2026-12-18/7,7,9,99.50,2026-12-18/8,8,99,60.00,2026-12-18/"
        "9,9,NULL,320.00,2026-12-18/10,10,10,300.00,2026-12-18/11,4,5,625.00,2026-12-18/12,8,6,60.00,2026-12-19/"
        "13,9,8,320.00,2026-12-20",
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
    for database, right, where in (("shop", on_shop, ""), (TRY, on_other, "It is right on shop, and wrong on other rows")):
        names, rows, problem = answer(database, "-f", name)
        if problem:
            return [problem], ""
        problems = compare(names, rows, right_names.split(","), cut(right))
        if problems:
            return ([where] if where else []) + problems, ""
        more = more or f"{many(rows)}, first: {line(rows[0])}"
    if name == "report.sql" and not re.search(r"\bOVER\b", bare, re.IGNORECASE):
        return ["The numbers are right", "Expected : a window, with OVER"], ""
    return [], more


def filled():
    """The rows that the pages use are in shop."""
    files = {CUSTOMERS: "../../18/shop-queries/fill.sql", ORDERS: "../../18/shop-queries/fill.sql",
             LINES: "../../20/shop-totals/lines.sql", FEED: "feed.sql"}
    for question in list(SHOP)[:2 + part]:
        _, rows, problem = answer("shop", "-c", question)
        if problem and question in (CUSTOMERS, ORDERS):
            return [problem, "Finish lectures seventeen and eighteen first"]
        if problem or rows != cut(SHOP[question]):
            return ["The rows are not the rows of the lecture", f"Type psql -f {files[question]}, then ask again"]
    return []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    changed = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(changed)] if changed else []


reader = argparse.ArgumentParser(prog="check_rows.py", description="Check the rows of lecture twenty-one")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("feed.sql").exists():
    print("NOT READY: this is not shop-rows. Check pwd.")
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
