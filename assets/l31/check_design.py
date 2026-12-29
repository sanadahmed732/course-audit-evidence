# Checks the design of lecture thirty-one. Run it from inside shop-design:
#   python ../check_design.py --part 1
#   python ../check_design.py --part 2     after source ../../17/shop-db/pg.env
# Part one reads YOUR refundsteps.csv, YOUR refundloads.csv and the first 5 lines of YOUR refunddesign.md. It needs no database.
# Part two reads the whole design, and plays eight nights with YOUR refundload.sql in a new database, which it removes at the end.
# It never touches yours.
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

HOUSE = f"check_design_{os.getpid()}"
not_ready = []

JOBS = {"ask the source which lines are new": "extract", "copy the new lines as they are": "extract", "keep only the last line of each refund": "transform",
        "take the minus away from an amount": "transform", "give one name to three spellings of paid": "transform", "write the rows into report.refunds": "load",
        "move the watermark": "load", "name a refund with no reason No reason": "transform"}
BECAUSE = {"extract": "It only reads the source, and it changes no value", "transform": "It applies a rule to the lines. It does not read the source, and it does not write the target",
           "load": "It writes, and it comes after everything else"}
# table: the pattern, the columns that can be a watermark, and why the other pattern is wrong
LOADS = {"reasons": ("full", (), "4 lines, and no date"), "drivers": ("full", (), "The app deletes a driver who leaves, and an incremental load never sees that"),
         "stock": ("full", (), "It has no date, so nothing says which lines are new"), "refunds": ("incremental", ("written_at",), "Only a few lines of almost 6000 are new in one night"),
         "visits": ("incremental", ("visit_id", "visited_at"), "200000 lines, and an old one never changes")}
FIRST = ("source", "target", "runs", "in_config", "not_in_config")
SECOND = ("watermark", "watermark_moves", "quiet_night", "checkpoint", "after_a_failure", "not_seen")
TABLES = """
CREATE SCHEMA shop;
CREATE SCHEMA work;
CREATE SCHEMA report;
CREATE SCHEMA control;
CREATE TABLE shop.refunds (line_id integer PRIMARY KEY, refund_id integer NOT NULL, refunded_at timestamp NOT NULL, written_at timestamp NOT NULL, status text NOT NULL, amount numeric(10,2));
CREATE TABLE report.refunds (refund_id integer PRIMARY KEY, status text NOT NULL, amount numeric(10,2) NOT NULL);
CREATE TABLE control.watermarks (table_name text PRIMARY KEY, watermark timestamp NOT NULL);
INSERT INTO control.watermarks VALUES ('orders', '2031-01-05 21:47'), ('refunds', '-infinity');
"""


def line(number, refund, asked, written, status, amount):
    return f"INSERT INTO shop.refunds VALUES ({number}, {refund}, '2031-01-{asked} 09:00', '2031-01-{written}', '{status}', {amount});"


# The nights come one after the other. Each one: what it is about, what the app writes, what is in the target after it, the watermark after it, and a hint.
NIGHTS = (
    ("Night 1, the first one", line(1, 1, 10, "10 12:00", "asked", 50) + line(2, 2, 10, "10 13:00", "asked", 60) + line(3, 1, 10, "11 09:30", "paid", 50),
     {1: ("paid", 50), 2: ("asked", 60)}, "2031-01-11 09:30:00", "Refund 1 has two lines, and the last one is true"),
    ("Night 2, and nothing is new", "", {1: ("paid", 50), 2: ("asked", 60)}, "2031-01-11 09:30:00", "The largest value of nothing is empty. The watermark has to stay where it is"),
    ("Night 3, one new refund after the quiet night", line(4, 3, 13, "13 10:00", "asked", 70), {1: ("paid", 50), 2: ("asked", 60), 3: ("asked", 70)}, "2031-01-13 10:00:00", "The line was written after the watermark"),
    ("Night 4, an old refund was paid", line(5, 2, 10, "14 11:00", "paid", 60), {1: ("paid", 50), 2: ("paid", 60), 3: ("asked", 70)}, "2031-01-14 11:00:00", "refunded_at stays old. written_at is new"),
    ("Night 5, one refund has two new lines", line(6, 4, 15, "15 10:00", "asked", 80) + line(7, 4, 15, "15 18:00", "rejected", 80),
     {1: ("paid", 50), 2: ("paid", 60), 3: ("asked", 70), 4: ("rejected", 80)}, "2031-01-15 18:00:00", "Keep only the last line of each refund"),
    ("Night 6, one new line, and somebody touched an old one", "UPDATE shop.refunds SET amount = 999 WHERE refund_id = 1;" + line(8, 5, 16, "16 10:00", "asked", 10),
     {1: ("paid", 50), 2: ("paid", 60), 3: ("asked", 70), 4: ("rejected", 80), 5: ("asked", 10)}, "2031-01-16 10:00:00", "Your file read an old line again. That is a full load"),
    ("Night 7, and it breaks: a line has no amount", line(9, 7, 17, "17 10:00", "asked", 20) + line(10, 6, 17, "17 11:00", "paid", "NULL"),
     None, "2031-01-16 10:00:00", "A night that breaks leaves nothing behind"),
    ("Night 8, after the app repaired the line", "UPDATE shop.refunds SET amount = 30 WHERE line_id = 10;",
     {1: ("paid", 50), 2: ("paid", 60), 3: ("asked", 70), 4: ("rejected", 80), 5: ("asked", 10), 6: ("paid", 30), 7: ("asked", 20)}, "2031-01-17 11:00:00", "The lines of the broken night have to come too"),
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


def table_of(name, header):
    """The rows of a file with commas, or a problem."""
    rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(text_of(name))) if any(cell.strip() for cell in row)]
    if not rows or rows[0] != header:
        raise RuntimeError(f"Expected : {','.join(header)} in the first line")
    for row in rows[1:]:
        if len(row) != len(header):
            raise RuntimeError(f"{row[0]}: Expected {len(header)} columns. Found {len(row)}. There can be no comma inside a column")
    return rows[1:]


def once(names, wanted):
    for name in names:
        if name not in wanted:
            raise RuntimeError(f"{name}: nobody asked for it")
    for name in wanted:
        if names.count(name) != 1:
            raise RuntimeError(f"{name}: Expected 1 line. Found {names.count(name)}")


def look_steps():
    rows = table_of("refundsteps.csv", ["job", "step"])
    once([row[0] for row in rows], JOBS)
    problems = []
    for job, step in rows:
        if step.lower() not in BECAUSE:
            problems.append(f"{job}: Expected extract, transform or load. Found {step or '(nothing)'}")
        elif step.lower() != JOBS[job]:
            problems += [f"{job}: it is not {step.lower()}", BECAUSE[JOBS[job]]]
    return problems


def look_loads():
    rows = table_of("refundloads.csv", ["table", "pattern", "watermark", "why"])
    once([row[0] for row in rows], LOADS)
    problems = []
    for table, pattern, watermark, why in rows:
        right, columns, because = LOADS[table]
        if pattern.lower() not in ("full", "incremental"):
            problems.append(f"{table}: Expected full or incremental. Found {pattern or '(nothing)'}")
        elif pattern.lower() != right:
            problems += [f"{table}: it is not {pattern.lower()}", because]
        elif right == "full" and watermark:
            problems.append(f"{table}: a full load needs no watermark. Found {watermark}")
        elif right == "incremental" and watermark.lower() not in columns:
            problems.append(f"{table}: the watermark is {watermark or '(nothing)'}. " + ("It stays old when an old refund is paid" if watermark.lower() == "refunded_at" else "Which column grows with each new line?"))
        elif len(why.split()) < 3:
            problems.append(f"{table}: there is no why")
    return problems


def look_design(wanted):
    said = {}
    for one in text_of("refunddesign.md").splitlines():
        found = re.match(r"\s*[-*]\s*([a-z_]+)\s*:(.*)", one)
        if found:
            if found[1] in said:
                return [f"{found[1]} is there twice, so nobody knows which one is right"]
            said[found[1]] = found[2].strip()
    problems = [f"There is no {name}" for name in wanted if not said.get(name)]
    if problems:
        return problems
    low = {name: said[name].lower() for name in wanted}
    if not re.search(r"\bshop\b", low["source"]):
        problems.append(f"source: Expected the schema that we read. Found {said['source']}")
    if not re.search(r"\breport\b", low["target"]):
        problems.append(f"target: Expected the schema that we write. Found {said['target']}")
    time = re.search(r"\b([01]\d|2[0-3]):([0-5]\d)$", low["runs"])
    if not time:
        problems.append("runs: Expected every night, and a time such as 21:15 at the end")
    elif "10:00" <= time[0] < "23:00":
        problems.append(f"runs: at {time[0]} the copy of tonight is not there yet. It arrives at 23:00, and the owner opens the report at 10:00")
    if "password" in low["in_config"]:
        problems.append("in_config: a password never goes into a file that Git keeps")
    if len(low["in_config"].split()) < 3:
        problems.append("in_config: Expected what we may want to change without touching the code")
    if "password" not in low["not_in_config"]:
        problems.append("not_in_config: Expected what never goes into that file, and where it stays")
    if "watermark" not in wanted:
        return problems
    if "written_at" not in low["watermark"]:
        problems.append("watermark: which column grows each time something happens to a refund?")
    if "before" in low["watermark_moves"] or not re.search(r"after|same transaction|together|end", low["watermark_moves"]):
        problems.append("watermark_moves: if it moves before the load, a night that breaks loses its lines")
    if not re.search(r"stay|same|keep|nothing|not move|does not", low["quiet_night"]):
        problems.append("quiet_night: Expected what happens to the watermark when there is nothing new")
    if len(low["checkpoint"].split()) < 4 or not re.search(r"step|last|from|after|day|month", low["checkpoint"]):
        problems.append("checkpoint: Expected how the first load goes on after it breaks")
    if not re.search(r"nothing|before|unchanged|same|old", low["after_a_failure"]):
        problems.append("after_a_failure: Expected what is in the target after a night that broke")
    if not re.search(r"delet|remov|gone|disappear", low["not_seen"]):
        problems.append("not_seen: a new line has a date. What has no line at all?")
    return problems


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
    """Work of the checker itself."""
    code, _, errors = psql(HOUSE, "-q", "-v", "ON_ERROR_STOP=1", "-f", "-", given=text)
    if code:
        raise RuntimeError(error(errors))


def look_load():
    name = "refundload.sql"
    text = re.sub(r"--.*", "", text_of(name))
    found = re.search(r"^\s*(\\\S+)", text, re.MULTILINE)
    if found:
        return [f"Expected : SQL only, and not {found[1]}"]
    if not re.search(r"\b(BEGIN|START\s+TRANSACTION)\b", text, re.IGNORECASE) or not re.search(r"\b(COMMIT|END)\b", text, re.IGNORECASE):
        return ["Expected : one transaction, from BEGIN to COMMIT"]
    ours(TABLES)
    before = {}
    for title, written, right, watermark, hint in NIGHTS:
        if written:
            ours(written)
        code, _, errors = psql(HOUSE, "-q", "-v", "ON_ERROR_STOP=1", "-f", name)
        broke = bool(code) or "ERROR" in errors
        if right is not None and broke:
            return [title, error(errors)] + ([hint] if title.startswith(("Night 2", "Night 7", "Night 8")) or "second time" in errors else [])
        if right is None and not broke:
            return [title, "Expected : an error, and the night stops. Found : it went on"]
        after = {int(row[0]): (row[1], float(row[2])) for row in rows_of("SELECT refund_id, status, amount FROM report.refunds")}
        wanted = before if right is None else right
        for refund in sorted(wanted.keys() | after.keys()):
            if after.get(refund) != wanted.get(refund):
                return [title, f"refund {refund}: Expected {say(wanted.get(refund))}. Found {say(after.get(refund))}", hint]
        marks = dict(rows_of("SELECT table_name, watermark FROM control.watermarks"))
        if marks.get("refunds") != watermark:
            return [title, f"The watermark of refunds: Expected {watermark}. Found {marks.get('refunds', '(nothing)')}", hint if not title.startswith("Night 1") else "It is the largest written_at of the lines that we loaded"]
        if marks.get("orders") != "2031-01-05 21:47:00":
            return [title, "The watermark of orders moved too, and this file is only about refunds"]
        before = after
    return []


def rows_of(question):
    code, screen, errors = psql(HOUSE, "-q", "--csv", "-t", "-c", question)
    if code:
        raise RuntimeError(error(errors))
    return [row for row in csv.reader(io.StringIO(screen)) if row]


def say(row):
    return f"{row[0]} {row[1]:.2f}" if row else "(nothing)"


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


reader = argparse.ArgumentParser(prog="check_design.py", description="Check the design of lecture thirty-one")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("clock.sql").exists():
    print("NOT READY: this is not shop-design. Check pwd.")
    sys.exit(1)
if part == 1:
    look(("refundsteps.csv", look_steps), ("refundloads.csv", look_loads), ("refunddesign.md", lambda: look_design(FIRST)), ("Git", saved))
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
look(("refunddesign.md", lambda: look_design(FIRST + SECOND)))
code, _, errors = psql("postgres", "-c", f"CREATE DATABASE {HOUSE}")
if code:
    show("new database", [error(errors)])
    finish()
try:
    look(("refundload.sql", look_load))
finally:
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {HOUSE} WITH (FORCE)")
look(("Git", saved))
finish()
