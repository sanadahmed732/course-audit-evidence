# Checks the pages of lecture twenty-nine. Run it from inside shop-spec:
#   python ../check_spec.py --part 1
#   python ../check_spec.py --part 2     after source ../../17/shop-db/pg.env
# Part one reads the first 11 lines of YOUR refunds.md. It needs no database.
# Part two reads YOUR refunds.md and YOUR refundmap.csv, and gives YOUR refundtest.sql good reports and bad ones in a new
# database, which it removes at the end. It never touches yours.
# Screen output is ASCII only.
import argparse
import csv
import io
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

HOUSE = f"check_spec_{os.getpid()}"
not_ready = []

FIRST = ("question", "decision", "reader", "metric", "excludes", "unit", "grain", "key", "month_of", "ready_by", "max_age_hours")
SECOND = ("allowed_error_percent", "against", "missing_rows", "repeated_keys", "out_of_scope", "signed_by")
VAGUE = r"real[ -]?time|soon|asap|accurate|accurately|everything|up[ -]to[ -]date|as fast as possible"
MAP = {"month": "shop.refunds.refunded_at", "branch": "shop.branches.name", "reason": "shop.reasons.reason", "refunds": "shop.refunds.amount", "whose_fault": ""}
LIMITS = {"repeated keys": 0, "missing rows": 0, "difference in percent": 0.5, "age in hours": 10}
TABLES = """
CREATE SCHEMA shop;
CREATE SCHEMA finance;
CREATE SCHEMA report;
CREATE TABLE shop.loads (report text PRIMARY KEY, loaded_until timestamp NOT NULL);
CREATE TABLE finance.closed_months (month text, branch text, reason text, refunds numeric(10,2) NOT NULL, PRIMARY KEY (month, branch, reason));
CREATE TABLE report.monthly_refunds (month text, branch text, reason text, refunds numeric);
"""
CLOSED = [("2031-01", "Tanta", "Late", "100"), ("2031-01", "Tanta", "Damaged", "100"), ("2031-01", "Alex", "Late", "400"), ("2030-12", "Tanta", "Late", "50")]


def report(**change):
    """The numbers of the accountant, with a few of them changed. None takes the row out."""
    rows = []
    for number, row in enumerate(CLOSED):
        value = change.get(f"row{number}", row[3])
        if value is not None:
            rows.append((*row[:3], value))
    return rows


# Each report: what it is about, the rows, until when the shop was loaded, and the tests that have to say FAIL.
MIDNIGHT = "2031-02-01 00:00"
REPORTS = (
    ("A good report", report(), MIDNIGHT, ()),
    ("A good report. Each row is half a percent away, and not more", report(row0="100.50", row1="99.50", row2="398", row3="50.25"), MIDNIGHT, ()),
    ("One row is there twice", [*report(), CLOSED[2]], MIDNIGHT, ("repeated keys",)),
    ("One key is there twice, with two amounts", [*report(), ("2031-01", "Alex", "Late", "400.10")], MIDNIGHT, ("repeated keys",)),
    ("A reason of one branch is missing", report(row1=None), MIDNIGHT, ("missing rows",)),
    ("A whole branch is missing", report(row2=None), MIDNIGHT, ("missing rows",)),
    ("One row is 5 too high, and another one is 5 too low", report(row0="105", row1="95"), MIDNIGHT, ("difference in percent",)),
    ("One row is 1 percent too low", report(row2="396"), MIDNIGHT, ("difference in percent",)),
    ("One row is 1 percent too high", report(row3="50.50"), MIDNIGHT, ("difference in percent",)),
    ("The shop was loaded until 21:00, and the last 3 hours are missing", report(), "2031-01-31 21:00", ("age in hours",)),
    ("Two things are wrong at the same time", report(row0="90", row3=None), MIDNIGHT, ("missing rows", "difference in percent")),
)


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
    text = text_of("refunds.md")
    lines = text.splitlines()
    if len(lines) >= 40:
        return [f"The page has {len(lines)} lines. Expected : under 40"]
    said = {}
    for line in lines:
        found = re.match(r"\s*[-*]\s*([a-z_]+)\s*:(.*)", line)
        if found:
            if found[1] in said:
                return [f"{found[1]} is there twice, so nobody knows which one is right"]
            said[found[1]] = found[2].strip()
    problems = [f"There is no {name}" for name in wanted if not said.get(name)]
    if problems:
        return problems
    for name in wanted:
        vague = re.search(rf"\b(?:{VAGUE})\b", said[name], re.IGNORECASE)
        if vague:
            problems.append(f"{name}: nobody can measure the words {vague[0].lower()}")
    words = {name: set(re.findall(r"[a-z]+", said[name].lower())) for name in wanted}

    def has(name, *stems):
        return any(word.startswith(stem) for word in words[name] for stem in stems)

    if not said["question"].endswith("?") or len(said["question"].split()) < 5:
        problems.append("question: Expected one sentence that ends with a question mark")
    if len(said["decision"].split()) < 5:
        problems.append("decision: Expected a sentence that says what the owner does with the number")
    if not has("metric", "refund", "money"):
        problems.append("metric: Expected what is added up, and it is about refunds")
    if not has("excludes", "reject"):
        problems.append("excludes: a refund that was rejected is not a refund, and the page does not say so")
    if not has("excludes", "fee", "delivery"):
        problems.append("excludes: the delivery fee is not in the number, and the page does not say so")
    if said["unit"].upper() != "EGP":
        problems.append(f"unit: Expected EGP. Found {said['unit']}")
    for part in ("month", "branch", "reason"):
        if not has("grain", part):
            problems.append(f"grain: the owner asks by {part}, and one row does not say it")
    key = re.findall(r"[a-z_]+", said["key"].lower())
    if sorted(key) != ["branch", "month", "reason"]:
        problems.append(f"key: {said['key']}. " + ("An amount can change, and the row is still the same row" if "refunds" in key else "Which columns are never the same in two rows?"))
    if said["month_of"].lower() != "refund":
        problems.append(f"month_of: Found {said['month_of']}. Read again which month the owner means")
    if "ready_by" in wanted and not any(line.startswith("ready_by") for line in problems) and not re.fullmatch(r"day 0?1 10:00", said["ready_by"].lower()):
        problems.append(f"ready_by: Found {said['ready_by']}. Read again when the owner opens the report")
    if number(said["max_age_hours"]) != 10:
        problems.append(f"max_age_hours: Found {said['max_age_hours']}. He opens it at 10:00, and he needs all of the last month until midnight")
    if "against" not in wanted:
        return problems
    if number(said["allowed_error_percent"]) != 0.5:
        problems.append(f"allowed_error_percent: Expected 0.5. Found {said['allowed_error_percent']}")
    if said["against"].lower() != "finance.closed_months":
        problems.append(f"against: Found {said['against']}. Where are the numbers of the accountant?")
    for name in ("missing_rows", "repeated_keys"):
        if number(said[name]) != 0:
            problems.append(f"{name}: Expected 0. Found {said[name]}")
    if not has("out_of_scope", "fault"):
        problems.append("out_of_scope: nobody knows yet whose fault a reason is, and the page does not say that it stays out")
    day = re.search(r"(\d{4}-\d\d-\d\d)$", said["signed_by"])
    try:
        date.fromisoformat(day[1] if day else "")
        signed = len(said["signed_by"].split()) > 1
    except ValueError:
        signed = False
    if not signed:
        problems.append("signed_by: Expected who said yes, and a day such as 2026-12-20 at the end")
    return problems


def look_map():
    rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(text_of("refundmap.csv"))) if any(cell.strip() for cell in row)]
    if not rows or rows[0] != ["target", "source", "rule", "known"]:
        return ["Expected : target,source,rule,known in the first line"]
    for row in rows[1:]:
        if len(row) != 4:
            return [f"{row[0]}: Expected 4 columns. Found {len(row)}. There can be no comma inside a column"]
    names = [row[0] for row in rows[1:]]
    for name in MAP:
        if names.count(name) != 1:
            return [f"{name}: Expected 1 line. Found {names.count(name)}"]
    problems = []
    for target, source, rule, known in rows[1:]:
        if target not in MAP:
            problems.append(f"{target}: nobody asked for it")
        elif target == "whose_fault":
            if source or known.lower() != "ask":
                problems.append("whose_fault: nobody has written it down. Expected no source, and ask in known")
            elif not rule.endswith("?"):
                problems.append("whose_fault: Expected a question in rule, with a question mark")
        elif known.lower() != "yes":
            problems.append(f"{target}: it is in the shop, so known is yes. Found {known or '(nothing)'}")
        elif source.lower() != MAP[target]:
            problems.append(f"{target}: it does not come from {source or '(nothing)'}. Look at the tables again: psql -d delivery -c \"\\d {MAP[target].rpartition('.')[0]}\"")
        elif len(rule.split()) < 2:
            problems.append(f"{target}: there is no rule")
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


def values(rows):
    return ", ".join("(" + ", ".join(f"'{cell}'" for cell in row) + ")" for row in rows)


def look_tests():
    name = "refundtest.sql"
    text = text_of(name)
    for one in re.findall(r"^\s*\\\S+", text, re.MULTILINE):
        return [f"Expected : SQL only, and not {one.strip()}"]
    ours(TABLES + f"INSERT INTO finance.closed_months VALUES {values(CLOSED)};")
    for title, rows, until, fails in REPORTS:
        # weekly_sales is there too, and it is always fresh: your test has to read the row of its own report.
        ours(f"TRUNCATE report.monthly_refunds, shop.loads; INSERT INTO report.monthly_refunds SELECT a, b, c, d::numeric FROM (VALUES {values(rows)}) AS t (a, b, c, d);"
             f"INSERT INTO shop.loads VALUES ('weekly_sales', '2031-02-01 09:59'), ('monthly_refunds', '{until}');")
        code, screen, errors = psql(HOUSE, "-q", "--csv", "-v", "now=2031-02-01 10:00", "-f", name, more={"PGOPTIONS": "-c default_transaction_read_only=on"})
        if code or "ERROR" in errors or "error:" in errors:
            return [title, error(errors)]
        got = list(csv.DictReader(io.StringIO(screen)))
        if not got:
            return [title, "Expected : 4 rows. Found : (nothing)"]
        if list(got[0]) != ["test", "allowed", "found", "result"]:
            return ["Expected : the columns test, allowed, found, result", f"Found    : {', '.join(map(str, got[0]))}"]
        if sorted(row["test"] or "" for row in got) != sorted(LIMITS):
            return [title, f"Expected : 4 rows: {', '.join(LIMITS)}", f"Found    : {', '.join(row['test'] or '(nothing)' for row in got)}"]
        for row in sorted(got, key=lambda row: list(LIMITS).index(row["test"])):
            if number(row["allowed"] or "") != LIMITS[row["test"]]:
                return [f"{row['test']}: allowed is {row['allowed']}. Expected {LIMITS[row['test']]}, as in refunds.md"]
            right = "FAIL" if row["test"] in fails else "PASS"
            if row["result"] != right:
                problems = [title, f"{row['test']}: Expected {right}. Found {row['result'] or '(nothing)'}, and found is {row['found'] or '(nothing)'}"]
                if title.startswith("One row is 5 too high") and number(row["found"] or "") == 0:
                    problems.append("In the total, the two mistakes hide each other. Look at each row alone")
                return problems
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


reader = argparse.ArgumentParser(prog="check_spec.py", description="Check the pages of lecture twenty-nine")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("sources.py").exists():
    print("NOT READY: this is not shop-spec. Check pwd.")
    sys.exit(1)
if part == 1:
    look(("refunds.md", lambda: look_page(FIRST)), ("Git", saved))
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
look(("refunds.md", lambda: look_page(FIRST + SECOND)), ("refundmap.csv", look_map))
code, _, errors = psql("postgres", "-c", f"CREATE DATABASE {HOUSE}")
if code:
    show("new database", [error(errors)])
    finish()
try:
    look(("refundtest.sql", look_tests))
finally:
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {HOUSE} WITH (FORCE)")
look(("Git", saved))
finish()
