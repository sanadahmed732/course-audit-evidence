# Checks the joins of lecture nineteen. Run it from inside shop-joins, after source ../../17/shop-db/pg.env:
#   python ../check_joins.py --part 1
#   python ../check_joins.py --part 2
# It connects to PostgreSQL with psql, as you do. It runs YOUR files on the database shop, and again on a new
# database with other rows, which it removes at the end. It compares the columns, the row count and the rows, in order.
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

TRY = f"check_joins_{os.getpid()}"
CUSTOMERS = "SELECT customer_id, name, card, joined_on FROM sales.customers ORDER BY customer_id"
ORDERS = "SELECT order_id, customer_id, ordered_on, amount, paid FROM sales.orders ORDER BY order_id"
PAYMENTS = "SELECT payment_id, order_id, paid_on, amount FROM sales.payments ORDER BY payment_id"
# The same tables, with rows that you have not seen.
OTHER = """
CREATE SCHEMA sales;
CREATE TABLE sales.customers (customer_id integer PRIMARY KEY, name text NOT NULL, card text UNIQUE, joined_on date NOT NULL);
CREATE TABLE sales.orders (order_id integer PRIMARY KEY, customer_id integer NOT NULL REFERENCES sales.customers,
    ordered_on date NOT NULL, amount numeric(10,2) NOT NULL CHECK (amount > 0), paid boolean NOT NULL DEFAULT false);
CREATE TABLE sales.payments (payment_id integer PRIMARY KEY, order_id integer, paid_on date NOT NULL,
    amount numeric(10,2) NOT NULL CHECK (amount > 0));
INSERT INTO sales.customers (customer_id, name, card, joined_on) VALUES
    (9, 'Tarek', NULL, '2026-10-01'), (3, 'Dina', '00140', '2026-10-02'), (4, 'Sami', '00017', '2026-10-03'),
    (5, 'Rana', NULL, '2026-10-04'), (6, 'Adel', '0009', '2026-10-05'), (7, 'Huda', '01200', '2026-10-06'),
    (1, 'Ziad', NULL, '2026-10-07');
INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount, paid) VALUES
    (31, 4, '2026-12-08', 100.00, false), (22, 3, '2026-12-01', 90.00, true), (23, 3, '2026-12-10', 300.00, false),
    (24, 6, '2026-11-30', 500.00, true), (25, 6, '2026-12-15', 299.99, false), (26, 7, '2026-12-08', 650.00, true),
    (27, 3, '2026-12-08', 45.00, true), (28, 5, '2027-01-02', 900.00, false);
INSERT INTO sales.payments (payment_id, order_id, paid_on, amount) VALUES
    (6, NULL, '2026-12-12', 45.00), (2, 26, '2026-12-09', 325.00), (3, 26, '2026-12-09', 325.00),
    (4, 23, '2026-12-11', 100.00), (5, 23, '2026-12-12', 100.00), (1, 22, '2026-12-01', 90.00),
    (7, 77, '2026-12-13', 500.00), (8, NULL, '2026-12-14', 45.00);
"""
# What each answer looks like: the columns, the rows on shop, and the rows on the other tables.
PART_ONE = {
    "big_orders.sql": ("order_id,name,amount",
        "3,Karim,480.00/5,Omar,1250.00/7,Laila,480.00/8,Mona,320.00/10,Omar,700.00/12,Karim,510.00",
        "23,Dina,300.00/24,Adel,500.00/26,Huda,650.00/28,Rana,900.00"),
    "every_customer.sql": ("customer_id,name,order_id,amount",
        "1,Mona,1,250.00/1,Mona,2,99.50/1,Mona,8,320.00/2,Karim,3,480.00/2,Karim,6,60.00/2,Karim,12,510.00/"
        "3,Salma,4,75.00/3,Salma,11,45.00/4,Omar,5,1250.00/4,Omar,10,700.00/5,nour,9,99.50/6,Hany ,NULL,NULL/"
        "7,Laila,7,480.00/8,Omar,NULL,NULL",
        "1,Ziad,NULL,NULL/3,Dina,22,90.00/3,Dina,23,300.00/3,Dina,27,45.00/4,Sami,31,100.00/5,Rana,28,900.00/"
        "6,Adel,24,500.00/6,Adel,25,299.99/7,Huda,26,650.00/9,Tarek,NULL,NULL"),
    "recent.sql": ("customer_id,name,order_id,ordered_on",
        "1,Mona,8,2026-12-14/2,Karim,6,2026-12-11/3,Salma,11,2026-12-18/4,Omar,10,2026-12-16/5,nour,9,2026-12-15/"
        "6,Hany ,NULL,NULL/7,Laila,7,2026-12-12/8,Omar,NULL,NULL",
        "1,Ziad,NULL,NULL/3,Dina,23,2026-12-10/4,Sami,NULL,NULL/5,Rana,28,2027-01-02/6,Adel,25,2026-12-15/"
        "7,Huda,NULL,NULL/9,Tarek,NULL,NULL"),
    "owes_nothing.sql": ("customer_id,name",
        "3,Salma/5,nour/6,Hany /7,Laila/8,Omar",
        "1,Ziad/7,Huda/9,Tarek"),
}
PART_TWO = {
    "payers.sql": ("payment_id,name,amount",
        "1,Karim,510.00/2,Mona,250.00/3,Salma,75.00/4,Omar,625.00/5,Omar,625.00/6,Laila,480.00/7,nour,99.50/"
        "8,unknown,60.00/9,unknown,320.00/10,Omar,300.00",
        "1,Dina,90.00/2,Huda,325.00/3,Huda,325.00/4,Dina,100.00/5,Dina,100.00/6,unknown,45.00/7,unknown,500.00/"
        "8,unknown,45.00"),
    "both_sides.sql": ("payment_id,order_id,state",
        "1,12,both/2,1,both/3,4,both/4,5,both/5,5,both/6,7,both/7,9,both/8,99,no order/9,NULL,no order/"
        "10,10,both/NULL,2,no payment/NULL,3,no payment/NULL,6,no payment/NULL,8,no payment/NULL,11,no payment",
        "1,22,both/2,26,both/3,26,both/4,23,both/5,23,both/6,NULL,no order/7,77,no order/8,NULL,no order/"
        "NULL,24,no payment/NULL,25,no payment/NULL,27,no payment/NULL,28,no payment/NULL,31,no payment"),
    "unknown_payments.sql": ("payment_id,order_id,amount",
        "8,99,60.00/9,NULL,320.00",
        "6,NULL,45.00/7,77,500.00/8,NULL,45.00"),
    "same_day.sql": ("order_id,other_id,ordered_on",
        "4,5,2026-12-09",
        "26,27,2026-12-08/26,31,2026-12-08/27,31,2026-12-08"),
    "movements.sql": ("day,kind,amount",
        "2026-11-28,order,510.00/2026-11-29,payment,510.00/2026-12-01,order,250.00/2026-12-02,payment,250.00/"
        "2026-12-05,order,99.50/2026-12-07,order,480.00/2026-12-09,order,75.00/2026-12-09,order,1250.00/"
        "2026-12-09,payment,75.00/2026-12-10,payment,625.00/2026-12-10,payment,625.00/2026-12-11,order,60.00/"
        "2026-12-12,order,480.00/2026-12-13,payment,480.00/2026-12-14,order,320.00/2026-12-15,order,99.50/"
        "2026-12-15,payment,99.50/2026-12-16,order,700.00/2026-12-16,payment,60.00/2026-12-17,payment,300.00/"
        "2026-12-17,payment,320.00/2026-12-18,order,45.00",
        "2026-11-30,order,500.00/2026-12-01,order,90.00/2026-12-01,payment,90.00/2026-12-08,order,45.00/"
        "2026-12-08,order,100.00/2026-12-08,order,650.00/2026-12-09,payment,325.00/2026-12-09,payment,325.00/"
        "2026-12-10,order,300.00/2026-12-11,payment,100.00/2026-12-12,payment,45.00/2026-12-12,payment,100.00/"
        "2026-12-13,payment,500.00/2026-12-14,payment,45.00/2026-12-15,order,299.99/2027-01-02,order,900.00"),
    "not_in_bank.sql": ("order_id",
        "11",
        "24/27"),
    "part_paid.sql": ("order_id",
        "10",
        "23"),
}
# The rows that lectures eighteen and nineteen put in shop.
SHOP = {
    CUSTOMERS: "1,Mona,00017,2026-11-02/2,Karim,00023,2026-11-15/3,Salma,NULL,2026-12-01/4,Omar,00031,2026-12-03/"
        "5,nour,00042,2026-12-04/6,Hany ,NULL,2026-12-06/7,Laila,00058,2026-12-10/8,Omar,00064,2026-12-14",
    ORDERS: "1,1,2026-12-01,250.00,t/2,1,2026-12-05,99.50,f/3,2,2026-12-07,480.00,f/4,3,2026-12-09,75.00,t/"
        "5,4,2026-12-09,1250.00,t/6,2,2026-12-11,60.00,f/7,7,2026-12-12,480.00,t/8,1,2026-12-14,320.00,f/"
        "9,5,2026-12-15,99.50,t/10,4,2026-12-16,700.00,f/11,3,2026-12-18,45.00,t/12,2,2026-11-28,510.00,t",
    PAYMENTS: "1,12,2026-11-29,510.00/2,1,2026-12-02,250.00/3,4,2026-12-09,75.00/4,5,2026-12-10,625.00/"
        "5,5,2026-12-10,625.00/6,7,2026-12-13,480.00/7,9,2026-12-15,99.50/8,99,2026-12-16,60.00/"
        "9,NULL,2026-12-17,320.00/10,10,2026-12-17,300.00",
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


def compare(names, rows, right_names, right_rows):
    """The first thing that is not as expected: the columns, then the row count, then the rows."""
    if names != right_names:
        return [f"Expected columns : {line(right_names)}", f"Found columns    : {line(names) or '(nothing)'}"]
    if len(rows) != len(right_rows):
        lost = next((row for row in right_rows if rows.count(row) < right_rows.count(row)), None)
        extra = next((row for row in rows if rows.count(row) > right_rows.count(row)), None)
        problems = [f"Expected : {many(right_rows)}", f"Found    : {many(rows)}"]
        if lost:
            problems.append(f"Missing  : {line(lost)}")
        elif extra:
            problems.append(f"Extra    : {line(extra)}")
        return problems
    for place, (row, right) in enumerate(zip(rows, right_rows), 1):
        if row != right:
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
    return [], more


def filled():
    """The rows that the pages use are in shop."""
    for question, right in list(SHOP.items())[:part + 1]:
        _, rows, problem = answer("shop", "-c", question)
        file = "payments.sql" if question == PAYMENTS else "../../18/shop-queries/fill.sql"
        if problem and question != PAYMENTS:
            return [problem, "Finish lectures seventeen and eighteen first"]
        if problem or rows != cut(right):
            return ["The rows are not the rows of the lecture", f"Type psql -f {file}, then ask again"]
    return []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    changed = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(changed)] if changed else []


reader = argparse.ArgumentParser(prog="check_joins.py", description="Check the joins of lecture nineteen")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("payments.sql").exists():
    print("NOT READY: this is not shop-joins. Check pwd.")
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
