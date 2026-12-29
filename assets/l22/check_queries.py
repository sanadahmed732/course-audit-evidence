# Checks the queries of lecture eighteen. Run it from inside shop-queries, after source ../../17/shop-db/pg.env:
#   python ../check_queries.py --part 1
#   python ../check_queries.py --part 2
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

TRY = f"check_queries_{os.getpid()}"
CUSTOMERS = "SELECT customer_id, name, card, joined_on FROM sales.customers ORDER BY customer_id"
ORDERS = "SELECT order_id, customer_id, ordered_on, amount, paid FROM sales.orders ORDER BY order_id"
# The same two tables, with rows that you have not seen.
OTHER = """
CREATE SCHEMA sales;
CREATE TABLE sales.customers (customer_id integer PRIMARY KEY, name text NOT NULL, card text UNIQUE, joined_on date NOT NULL);
CREATE TABLE sales.orders (order_id integer PRIMARY KEY, customer_id integer NOT NULL REFERENCES sales.customers,
    ordered_on date NOT NULL, amount numeric(10,2) NOT NULL CHECK (amount > 0), paid boolean NOT NULL DEFAULT false);
INSERT INTO sales.customers (customer_id, name, card, joined_on) VALUES
    (9, 'Tarek', NULL, '2026-10-01'), (3, ' Dina', '00140', '2026-10-02'), (4, 'SAMI', '00017', '2026-10-03'),
    (5, 'Rana ', NULL, '2026-10-04'), (6, 'Adel', '0009', '2026-10-05'), (7, 'huda', '01200', '2026-10-06'),
    (1, 'Ziad', NULL, '2026-10-07');
INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount, paid) VALUES
    (31, 4, '2026-12-14', 100.00, true), (22, 3, '2026-12-01', 90.00, true), (23, 3, '2026-12-01', 90.01, false),
    (24, 6, '2026-11-30', 500.00, true), (25, 4, '2026-12-15', 499.99, false), (26, 7, '2026-12-14', 99.99, true),
    (27, 3, '2026-12-08', 300.00, true), (28, 6, '2027-01-02', 299.99, false), (29, 9, '2026-12-08', 900.00, true),
    (20, 7, '2026-12-08', 500.00, false), (21, 4, '2026-10-20', 333.33, true);
"""
# What each answer looks like: the columns, the rows on shop, and the rows on the other tables.
PART_ONE = {
    "two_customers.sql": ("order_id,customer_id,ordered_on,amount,paid",
        "4,3,2026-12-09,75.00,t/5,4,2026-12-09,1250.00,t/11,3,2026-12-18,45.00,t",
        "21,4,2026-10-20,333.33,t/22,3,2026-12-01,90.00,t/27,3,2026-12-08,300.00,t/"
        "31,4,2026-12-14,100.00,t"),
    "top_three.sql": ("order_id,amount",
        "5,1250.00/10,700.00/12,510.00",
        "29,900.00/20,500.00/24,500.00"),
    "two_weeks.sql": ("order_id,ordered_on,amount",
        "1,2026-12-01,250.00/2,2026-12-05,99.50/3,2026-12-07,480.00/5,2026-12-09,1250.00/"
        "7,2026-12-12,480.00/8,2026-12-14,320.00",
        "23,2026-12-01,90.01/20,2026-12-08,500.00/27,2026-12-08,300.00/29,2026-12-08,900.00/"
        "26,2026-12-14,99.99/31,2026-12-14,100.00"),
    "buyers.sql": ("customer_id",
        "1/2/3/4/5/7",
        "3/4/6/7/9"),
    "discount.sql": ("order_id,amount,final",
        "5,1250.00,1125.00/10,700.00,630.00/12,510.00,459.00/3,480.00,432.00/7,480.00,432.00/"
        "8,320.00,288.00",
        "29,900.00,810.00/20,500.00,450.00/24,500.00,450.00/25,499.99,449.99/21,333.33,300.00/"
        "27,300.00,270.00"),
}
PART_TWO = {
    "no_card.sql": ("customer_id,name",
        "3,Salma/6,Hany ",
        "1,Ziad/5,Rana /9,Tarek"),
    "other_cards.sql": ("customer_id,name,card",
        "2,Karim,00023/3,Salma,NULL/4,Omar,00031/5,nour,00042/6,Hany ,NULL/7,Laila,00058/8,Omar,00064",
        "1,Ziad,NULL/3, Dina,00140/5,Rana ,NULL/6,Adel,0009/7,huda,01200/9,Tarek,NULL"),
    "sizes.sql": ("order_id,amount,size",
        "1,250.00,medium/2,99.50,small/3,480.00,medium/4,75.00,small/5,1250.00,large/6,60.00,small/"
        "7,480.00,medium/8,320.00,medium/9,99.50,small/10,700.00,large/11,45.00,small/12,510.00,large",
        "20,500.00,large/21,333.33,medium/22,90.00,small/23,90.01,small/24,500.00,large/25,499.99,medium/"
        "26,99.99,small/27,300.00,medium/28,299.99,medium/29,900.00,large/31,100.00,medium"),
    "names.sql": ("customer_id,clean,card",
        "1,mona,00017/2,karim,00023/3,salma,no card/4,omar,00031/5,nour,00042/6,hany,no card/"
        "7,laila,00058/8,omar,00064",
        "1,ziad,no card/3,dina,00140/4,sami,00017/5,rana,no card/6,adel,0009/7,huda,01200/"
        "9,tarek,no card"),
    "card_numbers.sql": ("customer_id,card_number",
        "8,64/7,58/5,42/4,31/2,23/1,17",
        "7,1200/3,140/4,17/6,9"),
    "months.sql": ("order_id,month",
        "12,2026-11/1,2026-12/2,2026-12/3,2026-12/4,2026-12/5,2026-12/6,2026-12/7,2026-12/8,2026-12/"
        "9,2026-12/10,2026-12/11,2026-12",
        "21,2026-10/24,2026-11/20,2026-12/22,2026-12/23,2026-12/25,2026-12/26,2026-12/27,2026-12/"
        "29,2026-12/31,2026-12/28,2027-01"),
}
not_ready = []


def show(name, problems, more=""):
    print(f"{'WRONG' if problems else 'OK':<8} {name:<18} {more}".rstrip(), flush=True)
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


def compare(names, rows, right_names, right_rows):
    """The first thing that is not as expected: the columns, then the row count, then the rows."""
    if names != right_names:
        return [f"Expected columns : {line(right_names)}", f"Found columns    : {line(names) or '(nothing)'}"]
    if len(rows) != len(right_rows):
        lost = next((row for row in right_rows if row not in rows), None)
        extra = next((row for row in rows if row not in right_rows), None)
        problems = [f"Expected : {len(right_rows)} rows", f"Found    : {len(rows)} rows"]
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
        return ["Expected : one SELECT in the file"], ""
    more = ""
    for database, right, where in (("shop", on_shop, ""), (TRY, on_other, "It is right on shop, and wrong on other rows")):
        names, rows, problem = answer(database, "-f", name)
        if problem:
            return [problem], ""
        problems = compare(names, rows, right_names.split(","), [row.split(",") for row in right.split("/")])
        if problems:
            return ([where] if where else []) + problems, ""
        more = more or f"{len(rows)} rows, first: {line(rows[0])}"
    return [], more


def filled():
    """The rows of fill.sql are in shop."""
    text = Path("fill.sql").read_text(encoding="utf-8")
    values = [[value.strip().strip("'") if value.strip() != "NULL" else "NULL" for value in row.split(", ")]
              for row in re.findall(r"^    \((.*)\)[,;]\s*$", text, re.MULTILINE)]
    values = [["t" if value == "true" else "f" if value == "false" else value for value in row] for row in values]
    for question, right in ((CUSTOMERS, [row for row in values if len(row) == 4]), (ORDERS, [row for row in values if len(row) == 5])):
        _, rows, problem = answer("shop", "-c", question)
        if problem:
            return [problem, "Finish lecture seventeen first: schema.sql, data.sql, changes.sql"]
        if rows != right:
            return ["The rows are not the rows of fill.sql", "Type psql -f fill.sql, then ask again"]
    return []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    changed = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(changed)] if changed else []


reader = argparse.ArgumentParser(prog="check_queries.py", description="Check the queries of lecture eighteen")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("fill.sql").exists():
    print("NOT READY: this is not shop-queries. Check pwd.")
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
