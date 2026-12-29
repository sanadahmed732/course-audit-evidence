# Checks the profile of lecture thirty. Run it from inside shop-profile, after source ../../17/shop-db/pg.env:
#   python ../check_profile.py --part 1
#   python ../check_profile.py --part 2
# Part one gives YOUR refundsize.sql other refunds in a new database, and reads the first 8 lines of YOUR refundprofile.md.
# Part two does the same with YOUR refundvalues.sql, reads the whole page, and looks at how YOU corrected refundmap.csv.
# It removes the new database at the end, and it never touches yours.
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

HOUSE = f"check_profile_{os.getpid()}"
not_ready = []

FIRST = {"one_line": None, "lines": 111, "refunds": 102, "arrives": None, "missing_nights": 3, "asked_age_hours": 10, "age_hours": 13, "fresh_enough": None}
SECOND = {"no_reason": 12, "repeated_refunds": 9, "below_zero": 13, "no_paid_day": 17, "to_ask": None}
HINTS = {"lines": "Count the lines, also the ones that came twice", "refunds": "Count each refund_id once", "missing_nights": "Ask nights.sql with -v feed=refunds",
         "asked_age_hours": "It is max_age_hours in refunds.md", "age_hours": "From data_until to 10:00, and not from the time at which the file arrived",
         "no_reason": "Some are empty, and some are a number that is not in shop.reasons", "repeated_refunds": "The lines minus the refunds",
         "below_zero": "Count the amounts below zero", "no_paid_day": "Count the lines with no paid_at"}
# target: the source, and the numbers that have to be in seen
MAP = {"month": ("shop.refunds.paid_at", (17,)), "branch": ("shop.branches.name", (0,)), "reason": ("shop.reasons.reason", (12,)), "refunds": ("shop.refunds.amount", (9, 13)), "whose_fault": ("", ())}
TABLES = """
CREATE SCHEMA shop;
CREATE TABLE shop.branches (branch_id integer PRIMARY KEY, name text NOT NULL);
CREATE TABLE shop.orders (line_id integer PRIMARY KEY, order_id integer, branch_id integer, ordered_at timestamp, channel text, status text, amount numeric(10,2), items_amount numeric(10,2), delivery_fee numeric(10,2));
CREATE TABLE shop.reasons (reason_id integer PRIMARY KEY, reason text NOT NULL);
CREATE TABLE shop.refunds (line_id integer PRIMARY KEY, refund_id integer, order_id integer, refunded_at timestamp, paid_at timestamp, status text, reason_id integer, amount numeric(10,2));
CREATE TABLE shop.arrivals (feed text, night date, arrived_at timestamp NOT NULL, data_until timestamp NOT NULL, PRIMARY KEY (feed, night));
INSERT INTO shop.reasons VALUES (1, 'Damaged'), (2, 'Late'), (3, 'Wrong item');
"""
# Each line: refund_id, whether it was paid, reason_id, amount
GOOD = [(1, True, 1, 50), (2, True, 2, 60), (3, True, 3, 70), (4, True, 1, 80)]
NIGHTS = [("refunds", "2031-01-30", "2031-01-30 23:00", "2031-01-30 21:00"), ("refunds", "2031-01-31", "2031-01-31 23:00", "2031-01-31 21:00")]
# Each case: what it is about, the lines, the nights, and what has to come out: lines, refunds, data_until, age_hours
SIZES = (
    ("Every refund came once", GOOD, NIGHTS, (4, 4, "2031-01-31 21:00:00", 13)),
    ("One refund came twice, and one came three times", [*GOOD, GOOD[0], GOOD[1], GOOD[1]], NIGHTS, (7, 4, "2031-01-31 21:00:00", 13)),
    ("The orders are fresher than the refunds", GOOD, [*NIGHTS, ("orders", "2031-01-31", "2031-02-01 01:00", "2031-02-01 00:30")], (4, 4, "2031-01-31 21:00:00", 13)),
    ("The last night did not come", GOOD, NIGHTS[:1], (4, 4, "2031-01-30 21:00:00", 37)),
    ("One more night comes after he opened the report", GOOD, [*NIGHTS, ("refunds", "2031-02-01", "2031-02-01 23:00", "2031-02-01 21:00")], (4, 4, "2031-01-31 21:00:00", 13)),
)
# Each case: what it is about, the lines, and what has to come out for each problem
VALUES = (
    ("Nothing is wrong", GOOD, (0, 0, 0, 0)),
    ("Two reasons are empty", [*GOOD, (5, True, None, 10), (6, True, None, 10)], (2, 0, 0, 0)),
    ("One reason is a number that is not in shop.reasons", [*GOOD, (5, True, 9, 10)], (1, 0, 0, 0)),
    ("One refund came three times", [*GOOD, GOOD[2], GOOD[2]], (0, 2, 0, 0)),
    ("Two different refunds have the same reason and the same amount", [*GOOD, (5, True, 1, 50)], (0, 0, 0, 0)),
    ("One amount is below zero, and one is zero", [*GOOD, (5, True, 1, -10), (6, True, 1, 0)], (0, 0, 1, 0)),
    ("Three refunds were never paid", [*GOOD, (5, False, 1, 10), (6, False, 2, 10), (7, False, 3, 10)], (0, 0, 0, 3)),
    ("Everything at the same time", [*GOOD, (5, False, None, -10), (5, False, None, -10), (6, True, 9, 10)], (3, 1, 2, 2)),
)
PROBLEMS = ("no reason", "repeated refunds", "below zero", "no paid day")


def show(name, problems, more=""):
    print(f"{'WRONG' if problems else 'OK':<8} {name:<18} {more}".rstrip(), flush=True)
    for line in problems:
        print("         " + line.encode("ascii", "backslashreplace").decode()[:125], flush=True)
    if problems:
        not_ready.append(name)


def finish():
    if not_ready:
        print("NOT READY: " + ", ".join(not_ready))
        sys.exit(1)
    print("READY")
    sys.exit()


def text_of(name):
    if not Path(name).exists():
        raise RuntimeError("There is no such file here")
    return Path(name).read_text(encoding="utf-8-sig", errors="replace")


def number(value):
    try:
        return float(value)
    except ValueError:
        return None


def look_page(wanted):
    text = text_of("refundprofile.md")
    said = {}
    for line in text.splitlines():
        found = re.match(r"\s*[-*]\s*([a-z_]+)\s*:(.*)", line)
        if found:
            if found[1] in said:
                return [f"{found[1]} is there twice, so nobody knows which one is right"]
            said[found[1]] = found[2].strip()
    problems = [f"There is no {name}" for name in wanted if not said.get(name)]
    if problems:
        return problems
    for name, right in wanted.items():
        if right is not None and number(said[name]) != right:
            problems.append(f"{name}: Found {said[name]}. {HINTS[name]}")
    if "refund" not in said["one_line"].lower():
        problems.append("one_line: Expected what one line of shop.refunds is")
    if "night" not in said["arrives"].lower() and "day" not in said["arrives"].lower():
        problems.append("arrives: Expected how often it comes")
    if said["fresh_enough"].lower() != "no":
        problems.append(f"fresh_enough: Found {said['fresh_enough']}. Put age_hours beside asked_age_hours")
    if "to_ask" in wanted and (not said["to_ask"].endswith("?") or len(said["to_ask"].split()) < 5):
        problems.append("to_ask: Expected one question, with a question mark at the end")
    return problems


def look_map():
    rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(text_of("refundmap.csv"))) if any(cell.strip() for cell in row)]
    if not rows or rows[0] != ["target", "source", "rule", "known", "seen"]:
        return ["Expected : target,source,rule,known,seen in the first line"]
    names = [row[0] for row in rows[1:]]
    for name in names:
        if name not in MAP:
            return [f"{name}: this is a new target, and nobody asked for it", "The profile corrects the map of lecture twenty-nine. It does not write a new one"]
    for name in MAP:
        if names.count(name) != 1:
            return [f"{name}: Expected 1 line. Found {names.count(name)}. The same 5 targets stay"]
    problems = []
    for row in rows[1:]:
        if len(row) != 5 and not (row[0] == "whose_fault" and len(row) == 4):
            problems.append(f"{row[0]}: Expected 5 columns. Found {len(row)}. There can be no comma inside a column")
            continue
        target, source, rule, known, seen = (*row, "")[:5]
        right, numbers = MAP[target]
        rule, seen = rule.lower(), seen.lower()
        if target == "whose_fault":
            if source or known.lower() != "ask" or not rule.endswith("?"):
                problems.append("whose_fault: a profile cannot answer it. Expected the same question as before, and ask in known")
            continue
        if known.lower() != "yes":
            problems.append(f"{target}: it is in the source, so known is yes. Found {known or '(nothing)'}")
        if source.lower() != right:
            problems.append(f"{target}: it does not come from {source or '(nothing)'}")
            if target == "month" and source.lower() == "shop.refunds.refunded_at":
                problems.append("refunded_at has a value also when no money went back. Count both columns by status")
        found = [int(one) for one in re.findall(r"(?<![\d.])\d+(?![\d.])", seen)]
        for one in numbers:
            if one not in found:
                problems.append(f"{target}: seen does not have the number that is asked for. Found {seen or '(nothing)'}")
                break
        if target == "reason" and not re.search(r"no reason|without|left|none|unknown|empty", rule):
            problems.append("reason: the rule does not say what happens to a refund with no reason")
        if target == "refunds" and not re.search(r"once|last|distinct|one time|one line", rule):
            problems.append("refunds: the rule does not say that each refund counts once")
        if target == "refunds" and not re.search(r"zero|minus|sign|abs|negative|positive", rule):
            problems.append("refunds: the rule does not say what happens to an amount below zero")
        if target == "refunds" and "paid" not in rule:
            problems.append("refunds: the rule does not say paid any more, and a rejected refund is not a refund")
    return problems


def psql(database, *words, given=None, more=None):
    """Run psql once. It never asks for a password: it takes the one from pg.env."""
    env = os.environ | {"PGDATABASE": database, "PGCLIENTENCODING": "UTF8", "PGCONNECT_TIMEOUT": "10"} | (more or {})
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
    """Work of the checker itself."""
    code, _, errors = psql(HOUSE, "-q", "-v", "ON_ERROR_STOP=1", "-f", "-", given=text)
    if code:
        raise RuntimeError(error(errors))


def fill(lines, nights):
    """Puts other refunds in the database of the checker."""
    rows = [f"({number}, {one}, {one}, '2031-01-10 12:00', {chr(39) + '2031-01-12 12:00' + chr(39) if paid else 'NULL'}, '{'paid' if paid else 'rejected'}', {reason or 'NULL'}, {amount})"
            for number, (one, paid, reason, amount) in enumerate(lines, 1)]
    came = [f"('{feed}', '{night}', '{arrived}', '{until}')" for feed, night, arrived, until in nights]
    ours(f"TRUNCATE shop.refunds, shop.arrivals; INSERT INTO shop.refunds VALUES {', '.join(rows)}; INSERT INTO shop.arrivals VALUES {', '.join(came)};")


def answer(name, columns):
    """Runs your file, and gives its rows. It can read, and it cannot write."""
    code, screen, errors = psql(HOUSE, "-q", "--csv", "-v", "now=2031-02-01 10:00", "-f", name, more={"PGOPTIONS": "-c default_transaction_read_only=on"})
    if code or "ERROR" in errors or "error:" in errors:
        raise RuntimeError(error(errors))
    got = list(csv.DictReader(io.StringIO(screen)))
    if not got:
        raise RuntimeError("Expected : a SELECT that gives rows. Found : (nothing)")
    if list(got[0]) != columns:
        raise RuntimeError(f"Expected : the columns {', '.join(columns)}. Found : {', '.join(map(str, got[0]))}")
    return got


def sql_only(name):
    found = re.search(r"^\s*(\\\S+)", text_of(name), re.MULTILINE)
    return [f"Expected : SQL only, and not {found[1]}"] if found else []


def look_size():
    name, columns = "refundsize.sql", ["lines", "refunds", "data_until", "age_hours"]
    if sql_only(name):
        return sql_only(name)
    for title, lines, nights, right in SIZES:
        fill(lines, nights)
        got = answer(name, columns)
        if len(got) != 1:
            return [title, f"Expected : 1 row. Found : {len(got)}"]
        for column, wanted in zip(columns, right):
            found = got[0][column] or "(nothing)"
            same = found == wanted if column == "data_until" else number(found) == wanted
            if not same:
                problems = [title, f"{column}: Expected {wanted}. Found {found}"]
                if column == "data_until" and found.endswith("23:00:00"):
                    problems.append("23:00 is when the file arrived. What is inside it stops at 21:00")
                return problems
    return []


def look_values():
    name = "refundvalues.sql"
    if sql_only(name):
        return sql_only(name)
    for title, lines, right in VALUES:
        fill(lines, NIGHTS)
        got = answer(name, ["problem", "lines"])
        if sorted(row["problem"] or "" for row in got) != sorted(PROBLEMS):
            return [title, f"Expected : 4 rows: {', '.join(PROBLEMS)}", f"Found    : {', '.join(row['problem'] or '(nothing)' for row in got)}"]
        found = {row["problem"]: row["lines"] or "(nothing)" for row in got}
        for problem, wanted in zip(PROBLEMS, right):
            if number(found[problem]) != wanted:
                return [title, f"{problem}: Expected {wanted}. Found {found[problem]}"]
    return []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    names = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(names)] if names else []


def look(*steps):
    for name, check in steps:
        try:
            problems = check()
        except RuntimeError as problem:
            problems = [str(problem)]
        show(name, problems[:6])


reader = argparse.ArgumentParser(prog="check_profile.py", description="Check the profile of lecture thirty")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("amounts.sql").exists():
    print("NOT READY: this is not shop-profile. Check pwd.")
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
    ours(TABLES)
    if part == 1:
        look(("refundsize.sql", look_size))
    else:
        look(("refundvalues.sql", look_values))
finally:
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {HOUSE} WITH (FORCE)")
if part == 1:
    look(("refundprofile.md", lambda: look_page(FIRST)))
else:
    look(("refundprofile.md", lambda: look_page(FIRST | SECOND)), ("refundmap.csv", look_map))
look(("Git", saved))
finish()
