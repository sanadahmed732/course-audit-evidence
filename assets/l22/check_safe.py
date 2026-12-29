# Checks the changes of lecture twenty-two. Run it from inside shop-safe, after source ../../17/shop-db/pg.env:
#   python ../check_safe.py --part 1
#   python ../check_safe.py --part 2
# It connects to PostgreSQL with psql, as you do. It never touches the database shop: it makes a new database, runs YOUR
# files there, compares the tables before and after, and removes the database at the end.
# It also stops your change half-way on purpose: a table refuses, or the connection dies. Then nothing may be left.
# Screen output is ASCII only.
import argparse
import csv
import io
import os
import re
import shutil
import subprocess
import sys
import threading
from decimal import Decimal
from pathlib import Path

TRY = f"check_safe_{os.getpid()}"
COLUMNS = {
    "sales.payments": "payment_id, order_id, paid_on, amount",
    "sales.orders": "order_id, customer_id, ordered_on, amount, paid",
    "sales.lines": "line_id, order_id, product, region, amount",
    "sales.feed": "line_id, payment_id, order_id, amount, sent_on",
    "sales.customers": "customer_id, name",
}
TABLES = """
SET client_min_messages = warning;
DROP SCHEMA IF EXISTS sales CASCADE;
CREATE SCHEMA sales;
CREATE TABLE sales.customers (customer_id integer PRIMARY KEY, name text NOT NULL, card text UNIQUE, joined_on date NOT NULL);
CREATE TABLE sales.orders (order_id integer PRIMARY KEY, customer_id integer NOT NULL REFERENCES sales.customers,
    ordered_on date NOT NULL, amount numeric(10,2) NOT NULL CHECK (amount > 0), paid boolean NOT NULL DEFAULT false);
CREATE TABLE sales.payments (payment_id integer PRIMARY KEY, order_id integer, paid_on date NOT NULL,
    amount numeric(10,2) NOT NULL CHECK (amount > 0));
CREATE TABLE sales.lines (line_id integer PRIMARY KEY, order_id integer NOT NULL, product text NOT NULL, region text,
    amount numeric(10,2) NOT NULL CHECK (amount > 0));
CREATE TABLE sales.feed (line_id integer PRIMARY KEY, payment_id integer NOT NULL, order_id integer,
    amount numeric(10,2) NOT NULL CHECK (amount > 0), sent_on date NOT NULL);
"""
# The rows of shop, as lectures eighteen to twenty-one left them.
SHOP = TABLES + """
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
INSERT INTO sales.feed (line_id, payment_id, order_id, amount, sent_on) VALUES
    (1, 1, 12, 510.00, '2026-12-18'), (2, 2, 1, 250.00, '2026-12-18'), (3, 3, 4, 75.00, '2026-12-18'),
    (4, 4, 5, 625.00, '2026-12-18'), (5, 5, 5, 625.00, '2026-12-18'), (6, 6, 7, 480.00, '2026-12-18'),
    (7, 7, 9, 99.50, '2026-12-18'), (8, 8, 99, 60.00, '2026-12-18'), (9, 9, NULL, 320.00, '2026-12-18'),
    (10, 10, 10, 300.00, '2026-12-18'), (11, 4, 5, 625.00, '2026-12-18'), (12, 8, 6, 60.00, '2026-12-19'),
    (13, 9, 8, 320.00, '2026-12-20');
"""
# The same tables, with rows that you have not seen.
OTHER = TABLES + """
INSERT INTO sales.customers (customer_id, name, card, joined_on) VALUES
    (2, 'Dina', '00140', '2026-10-02'), (4, 'Sami', '00017', '2026-10-03'), (5, 'Rana', NULL, '2026-10-04'),
    (6, 'Adel', '0009', '2026-10-05'), (7, 'Sami', '01200', '2026-10-06'), (9, 'Tarek', NULL, '2026-10-01');
INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount, paid) VALUES
    (3, 2, '2026-12-08', 515.50, false), (8, 4, '2026-12-10', 300.00, false), (22, 2, '2026-12-01', 90.00, true),
    (24, 6, '2026-11-30', 500.00, true), (25, 6, '2026-12-15', 200.00, false), (26, 6, '2027-01-02', 200.00, false),
    (27, 7, '2026-12-08', 45.00, false), (28, 5, '2027-01-02', 900.00, false), (29, 7, '2026-12-12', 99.99, false),
    (30, 5, '2026-10-20', 50.00, false);
INSERT INTO sales.payments (payment_id, order_id, paid_on, amount) VALUES
    (40, 24, '2026-12-01', 500.00), (21, 22, '2026-12-01', 90.00), (22, 8, '2026-12-11', 100.00),
    (23, 77, '2026-12-14', 50.00);
INSERT INTO sales.lines (line_id, order_id, product, region, amount) VALUES
    (1, 3, 'Rice', 'Alex', 315.50), (2, 3, 'Soap', NULL, 200.00), (3, 22, 'Tea', 'Cairo', 90.00),
    (4, 8, 'Rice', 'Cairo', 150.00), (5, 24, 'Oil', NULL, 500.00), (6, 8, 'Soap', 'Alex', 100.00),
    (7, 8, 'Tea', 'Alex', 50.00), (8, 27, 'Tea', NULL, 45.00), (9, 28, 'Rice', 'Tanta', 900.00),
    (10, 29, 'Oil', 'Tanta', 99.99), (11, 30, 'Tea', 'Alex', 50.00), (12, 25, 'Oil', 'Cairo', 200.00),
    (13, 26, 'Tea', 'Alex', 200.00);
INSERT INTO sales.feed (line_id, payment_id, order_id, amount, sent_on) VALUES
    (1, 22, 8, 300.00, '2026-12-14'), (2, 24, NULL, 45.00, '2026-12-15'), (3, 21, 22, 90.00, '2026-12-02'),
    (4, 22, 8, 100.00, '2026-12-12'), (5, 23, 77, 50.00, '2026-12-14'), (6, 23, 30, 50.00, '2026-12-16'),
    (7, 25, 25, 120.00, '2026-12-16'), (8, 26, 25, 80.00, '2026-12-17'), (9, 27, 28, 500.00, '2027-01-03'),
    (10, 28, 26, 250.00, '2027-01-04'), (11, 28, 26, 250.00, '2027-01-04');
"""
PLACES = (("shop", SHOP), ("other", OTHER))
# What each change does: the rows that go, and the rows that come. Everything else stays as it was.
CHANGES = {
    "pay.sql": {
        "shop": {"sales.orders": ("3,2,2026-12-07,480.00,f", "3,2,2026-12-07,480.00,t"),
                 "sales.payments": ("", "11,3,2026-12-20,480.00")},
        "other": {"sales.orders": ("3,2,2026-12-08,515.50,f", "3,2,2026-12-08,515.50,t"),
                  "sales.payments": ("", "41,3,2026-12-20,515.50")},
    },
    "cancel.sql": {
        "shop": {"sales.orders": ("8,1,2026-12-14,320.00,f", ""), "sales.lines": ("11,8,Oil,Cairo,320.00", "")},
        "other": {"sales.orders": ("8,4,2026-12-10,300.00,f", ""),
                  "sales.lines": ("4,8,Rice,Cairo,150.00/6,8,Soap,Alex,100.00/7,8,Tea,Alex,50.00", "")},
    },
    "load.sql": {
        "shop": {"sales.orders": ("6,2,2026-12-11,60.00,f/8,1,2026-12-14,320.00,f",
                                  "6,2,2026-12-11,60.00,t/8,1,2026-12-14,320.00,t"),
                 "sales.payments": ("8,99,2026-12-16,60.00/9,NULL,2026-12-17,320.00",
                                    "8,6,2026-12-16,60.00/9,8,2026-12-17,320.00")},
        "other": {"sales.orders": ("8,4,2026-12-10,300.00,f/25,6,2026-12-15,200.00,f/26,6,2027-01-02,200.00,f/"
                                   "30,5,2026-10-20,50.00,f",
                                   "8,4,2026-12-10,300.00,t/25,6,2026-12-15,200.00,t/26,6,2027-01-02,200.00,t/"
                                   "30,5,2026-10-20,50.00,t"),
                  "sales.payments": ("22,8,2026-12-11,100.00/23,77,2026-12-14,50.00",
                                     "22,8,2026-12-11,300.00/23,30,2026-12-14,50.00/24,NULL,2026-12-15,45.00/"
                                     "25,25,2026-12-16,120.00/26,25,2026-12-17,80.00/27,28,2027-01-03,500.00/"
                                     "28,26,2027-01-04,250.00")},
    },
}
# An order comes in and an order changes, and then months.sql runs again.
LATER = """
INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount) VALUES (60, 4, '2027-02-01', 70.00), (61, 4, '2026-12-30', 30.00);
UPDATE sales.orders SET amount = amount + 5 WHERE order_id = 3;
"""
MONTHS = {
    "shop": ("2026-11,1,510.00/2026-12,11,3859.00", "2026-11,1,510.00/2026-12,12,3894.00/2027-02,1,70.00"),
    "other": ("2026-10,1,50.00/2026-11,1,500.00/2026-12,6,1250.49/2027-01,2,1100.00",
              "2026-10,1,50.00/2026-11,1,500.00/2026-12,7,1285.49/2027-01,2,1100.00/2027-02,1,70.00"),
}
CHEAPER = {"shop": "4203.05", "other": "2669.44"}
BUYERS = {"shop": "1,669.50/2,1050.00/3,120.00/4,1950.00/5,99.50/7,480.00",
          "other": "2,605.50/4,300.00/5,950.00/6,900.00/7,144.99"}
REFUSES = "RAISE EXCEPTION 'stopped on purpose';"
DIES = "PERFORM pg_terminate_backend(pg_backend_pid()); PERFORM pg_sleep(10); RETURN NULL;"
# A sequence is not taken back with the rest, so it remembers that the table was really changed.
SEEN = """
CREATE SEQUENCE sales.seen;
CREATE FUNCTION sales.look() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN PERFORM nextval('sales.seen'); RETURN NEW; END $$;
CREATE TRIGGER look BEFORE UPDATE ON sales.orders FOR EACH ROW EXECUTE FUNCTION sales.look();
"""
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


def settings(database):
    return os.environ | {"PGDATABASE": database, "PGCLIENTENCODING": "UTF8", "PGCONNECT_TIMEOUT": "10"}


def psql(database, *words, given=None):
    """Run psql once. It never asks for a password: it takes the one from pg.env."""
    try:
        done = subprocess.run([PSQL, "-X", "-w", *words], env=settings(database), input=given or "", capture_output=True,
                              encoding="utf-8", errors="replace", timeout=60)
        return done.returncode, done.stdout, done.stderr
    except subprocess.TimeoutExpired:
        return 3, "", "ERROR: still running after 60 seconds"


def error(text):
    """The first line that says what went wrong."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    line = next((line for line in lines if "ERROR" in line or "FATAL" in line or "failed" in line), lines[0] if lines else "(nothing)")
    return line.rpartition(" failed: ")[2]


def ours(text):
    """Work of the checker itself. When it does not succeed, there is nothing to check."""
    code, screen, errors = psql(TRY, "-q", "--csv", "-P", "null=NULL", "-v", "ON_ERROR_STOP=1", "-f", "-", given=text)
    if code:
        raise RuntimeError(error(errors))
    return screen


def cut(text):
    return [row.split(",") for row in text.split("/")] if text else []


def line(row):
    return " | ".join(row)


def tables():
    """All the rows of all the tables, as they are now."""
    screen = ours("".join(f"\\echo == {name}\nSELECT {columns} FROM {name} ORDER BY 1;\n" for name, columns in COLUMNS.items()))
    found, name = {}, ""
    for row in csv.reader(io.StringIO(screen)):
        if row and row[0].startswith("== "):
            name, header = row[0][3:], True
            found[name] = []
        elif row and header:
            header = False
        elif row:
            found[name].append(row)
    return found


def compare(right, found, places=COLUMNS):
    """The first two rows that are not as expected."""
    problems = []
    for name in places:
        problems += [f"Missing  : {name} | {line(row)}" for row in right[name] if row not in found[name]]
        problems += [f"Extra    : {name} | {line(row)}" for row in found[name] if row not in right[name]]
        if not problems and sorted(right[name]) != sorted(found[name]):
            problems = [f"Twice    : {name}"]
    return problems[:2]


def changed(before, change):
    """What the tables have to look like after the change."""
    right = {name: list(rows) for name, rows in before.items()}
    for name, (gone, come) in change.items():
        right[name] = [row for row in right[name] if row not in cut(gone)] + cut(come)
    return right


def run(name):
    """Your file, just as you run it: psql -f, which goes on after an error."""
    return psql(TRY, "-f", name)


def stop_at(table, how):
    """From now on, this table does not let any change through."""
    ours(f"CREATE FUNCTION sales.stop() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN {how} END $$;"
         f"CREATE TRIGGER stop BEFORE INSERT OR UPDATE OR DELETE ON {table} FOR EACH STATEMENT EXECUTE FUNCTION sales.stop();")


def check_change(name, again=False):
    """A change over two tables: right on both sets of rows, right when it runs again, and never half of it."""
    for place, rows in PLACES:
        ours(rows)
        before = tables()
        right = changed(before, CHANGES[name][place])
        code, _, errors = run(name)
        problems = compare(right, tables())
        if problems and "ERROR" in errors:
            problems = [error(errors)]
        if problems:
            return (["It is right on the rows of shop, and wrong on other rows"] if place == "other" else []) + problems, ""
        if again:
            _, _, errors = run(name)
            problems = compare(right, tables())
            if problems or "ERROR" in errors:
                return ["The first run is right, and the second run is not"] + (problems or [error(errors)]), ""
    for how, words in ((REFUSES, "refused the change"), (DIES, "was changing when the connection died")):
        for table in CHANGES[name]["shop"]:
            ours(SHOP)
            before = tables()
            stop_at(table, how)
            run(name)
            left = compare(before, tables())
            if left:
                return ["It is right when nothing goes wrong, but half of it can stay",
                        f"On purpose : {table} {words}", *left], ""
    return [], "all of it, or nothing" + (", and the same when it runs again" if again else "")


def check_undo(name):
    """It changes the table, shows the total, and leaves nothing behind."""
    if not re.search(r"\b(ROLLBACK|ABORT)\b", re.sub(r"--[^\n]*", "", Path(name).read_text(encoding="utf-8", errors="replace")), re.IGNORECASE):
        return ["Expected : ROLLBACK, so that the file itself takes the change back"], ""
    for place, rows in PLACES:
        ours(rows + SEEN)
        before = tables()
        code, screen, errors = psql(TRY, "-q", "--csv", "-f", name)
        if "ERROR" in errors or code:
            return [error(errors)], ""
        left = compare(before, tables())
        if left:
            return ["The change is still there", *left], ""
        shown = [row for row in csv.reader(io.StringIO(screen)) if row]
        if shown != [["total"], [CHEAPER[place]]]:
            return [f"Expected : total | {CHEAPER[place]}", f"Found    : {' | '.join(line(row) for row in shown) or '(nothing)'}"], ""
        if "t" not in ours("SELECT is_called FROM sales.seen;").split():
            return ["The number is right, but the table was never changed", "Expected : change it, show the total, take it back"], ""
    return [], "changed, shown, and nothing is left"


def check_months(name):
    """A table to read: right the first time, and right again after the orders change."""
    ask = "SELECT month, orders, total FROM sales.months ORDER BY month;"
    for place, rows in PLACES:
        ours(rows)
        for right, when in zip(MONTHS[place], ("first", "second")):
            if when == "second":
                ours(LATER)
            before = tables()
            _, _, errors = run(name)
            if "ERROR" in errors:
                return [f"The {when} run stops", error(errors)], ""
            try:
                found = [row for row in csv.reader(io.StringIO(ours(ask))) if row][1:]
            except RuntimeError as problem:
                return [str(problem)], ""
            problems = compare({"sales.months": cut(right)}, {"sales.months": found}, ["sales.months"])
            if problems:
                return ([f"The first run is right, and the {when} run is not"] if when == "second" else []) + problems, ""
            if compare(before, tables()):
                return ["Another table changed too", *compare(before, tables())], ""
    return [], "right again after the orders change"


def steps(name):
    """The statements of the file, one by one. A comment is not a statement."""
    text = re.sub(r"--[^\n]*", "", Path(name).read_text(encoding="utf-8", errors="replace"))
    return [one.strip() for one in text.split(";") if one.strip()]


def check_same(name):
    """Two queries in one window. After each statement, another window adds an order."""
    for place, rows in PLACES:
        for others in (False, True):
            ours(rows)
            talk = subprocess.Popen([PSQL, "-X", "-w", "-q", "--csv"], env=settings(TRY), stdin=subprocess.PIPE,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
            late = threading.Timer(60, talk.kill)
            late.daemon = True
            late.start()
            answers = []
            for number, one in enumerate(steps(name)):
                talk.stdin.write(f"{one};\n\\echo == {number}\n")
                talk.stdin.flush()
                screen = ""
                while (row := talk.stdout.readline()) not in ("", f"== {number}\n"):
                    screen += row
                if "ERROR" in screen or "FATAL" in screen:
                    talk.kill()
                    return [error(screen)], ""
                answers += [list(csv.reader(io.StringIO(screen)))] if screen.strip() else []
                if others:
                    ours(f"INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount) VALUES ({70 + number}, 4, '2026-12-31', 200.00);")
            talk.stdin.close()
            talk.wait()
            late.cancel()
            if [answer[0] for answer in answers] != [["total"], ["customer_id", "total"]]:
                return ["Expected : total, and then customer_id | total",
                        "Found    : " + (", and then ".join(line(answer[0]) for answer in answers) or "(nothing)")], ""
            one, many = Decimal(answers[0][1][0]), sum(Decimal(row[1]) for row in answers[1][1:])
            if not others and answers[1][1:] != cut(BUYERS[place]):
                return [f"Expected : {line(cut(BUYERS[place])[0])} in the first row of the second query",
                        f"Found    : {line(answers[1][1]) if answers[1][1:] else '(nothing)'}"], ""
            if one != many:
                return ["Another window added an order between the two queries" if others else "The two queries do not agree",
                        f"First    : {one}", f"Second   : {many}, all the customers together"], ""
    return [], "the two queries agree, also when an order comes in"


def check(name):
    """One file. It may only talk to the database that it is given."""
    if re.search(r"^\s*\\", Path(name).read_text(encoding="utf-8", errors="replace"), re.MULTILINE):
        return ["Expected : only SQL in the file, and no line that begins with a backslash"], ""
    try:
        if name in CHANGES:
            return check_change(name, again=name == "load.sql")
        return {"undo.sql": check_undo, "months.sql": check_months, "same.sql": check_same}[name](name)
    except RuntimeError as problem:
        return [str(problem)], ""


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    names = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(names)] if names else []


reader = argparse.ArgumentParser(prog="check_safe.py", description="Check the changes of lecture twenty-two")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("back.sql").exists():
    print("NOT READY: this is not shop-safe. Check pwd.")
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

try:
    code, _, errors = psql("postgres", "-c", f"CREATE DATABASE {TRY}")
    if code:
        show("new database", [error(errors)])
        finish()
    for name in ("pay.sql", "cancel.sql", "undo.sql") if part == 1 else ("load.sql", "months.sql", "same.sql"):
        if Path(name).exists():
            show(name, *check(name))
        else:
            show(name, ["There is no such file here"])
finally:
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {TRY} WITH (FORCE)")
if part == 2:
    show("Git", saved())
finish()
