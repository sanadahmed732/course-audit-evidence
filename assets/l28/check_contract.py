# Checks the contracts of lecture twenty-eight. Run it from inside shop-contract:
#   python ../check_contract.py --part 1
#   python ../check_contract.py --part 2     after source ../../17/shop-db/pg.env
# Part one reads kinds.csv, sends files of its own through YOUR gate, and compares contracts of its own with YOUR compare.py.
# Part two reads YOUR deliveries.json, looks at what YOUR gate lets through, and runs YOUR expire_drivers.sql in a new
# database, which it removes at the end. It never touches yours.
# Screen output is ASCII only.
import argparse
import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HOUSE = f"check_contract_{os.getpid()}"
HERE = Path.cwd()
not_ready = []

KINDS = {"a new column arrives": "compatible", "the branch is not sent any more": "breaking", "amount is now called total": "breaking",
         "amount is 120 EGP and no longer 120": "breaking", "the columns come in another order": "compatible",
         "amount is in piasters and no longer in pounds": "breaking", "the coupon was optional and now it always comes": "compatible",
         "the branch always came and now it can be empty": "breaking"}
BECAUSE = {"a new column arrives": "The gate leaves it out, and the rest is as before", "the columns come in another order": "We read by name, and not by place",
           "amount is now called total": "For the reader, amount is gone", "amount is in piasters and no longer in pounds": "No program stops, and every total is a hundred times too big",
           "the coupon was optional and now it always comes": "The reader could live without it, and now gets more",
           "the branch always came and now it can be empty": "The reader trusts that there is a value"}


def field(name, kind="text", required=True, **more):
    return {"name": name, "type": kind, "required": required, "personal": False, "store": True, "keep_days": None} | more


OLD = [field("ticket", "integer"), field("day", "date"), field("seat"), field("price", "number"), field("gift", required=False), field("points", "integer", False)]
# Each pair: what it is about, the new fields, and the lines that have to come out.
PAIRS = (
    ("Nothing changed", OLD, []),
    ("Only the order and a label changed", [OLD[3], OLD[0], OLD[2] | {"personal": True}, OLD[1], OLD[5], OLD[4]], []),
    ("New fields", [*OLD, field("hall"), field("rating", "integer", False)], ["OK hall added", "OK rating added"]),
    ("A required field is gone", OLD[:2] + OLD[3:], ["BREAKING seat removed"]),
    ("An optional field is gone", OLD[:4] + OLD[5:], ["OK gift removed"]),
    ("A field has a new name", [*OLD[:3], field("cost", "number"), *OLD[4:]], ["BREAKING price removed", "OK cost added"]),
    ("A type changed", [*OLD[:3], field("price"), *OLD[4:]], ["BREAKING price type"]),
    ("A required field is optional now", [*OLD[:2], field("seat", required=False), *OLD[3:]], ["BREAKING seat optional"]),
    ("An optional field is required now", [*OLD[:4], field("gift"), OLD[5]], ["OK gift required"]),
    ("Two changes in one field", [*OLD[:5], field("points", "number", True)], ["BREAKING points type", "OK points required"]),
    ("Many changes", [field("ticket"), OLD[1], field("price", "number", False), field("gift", required=False), field("bus", required=False)],
     ["BREAKING ticket type", "BREAKING seat removed", "BREAKING price optional", "OK points removed", "OK bus added"]),
)
# Each file: what it is about, the text, and whether the gate has to let it through.
FILES = (
    ("A good file, with the columns in another order", "price,ticket,seat,day,points,gift\n70.50,1,A4,2026-12-01,,yes\n80,2,B1,2026-12-02,12,\n", True, ""),
    ("An optional column is missing", "ticket,day,seat,price,gift\n1,2026-12-01,A4,70.50,yes\n", True, ""),
    ("A new column", "ticket,day,seat,price,gift,points,passport\n1,2026-12-01,A4,70.50,,3,X000\n", True, "passport"),
    ("A required column is missing", "ticket,day,seat,gift,points\n1,2026-12-01,A4,,3\n", False, "price"),
    ("A required cell is empty", "ticket,day,seat,price,gift,points\n1,2026-12-01,A4,70.50,,3\n2,2026-12-01,,70.50,,3\n", False, "seat"),
    ("A number that is not a number", "ticket,day,seat,price,gift,points\n1,2026-12-01,A4,70 EGP,,3\n", False, "price"),
    ("A day that is not a date", "ticket,day,seat,price,gift,points\n1,31 December,A4,70.50,,3\n", False, "day"),
    ("An optional cell of the wrong type", "ticket,day,seat,price,gift,points\n1,2026-12-01,A4,70.50,,many\n", False, "points"),
)
# type, required, personal, store, keep_days
SOURCE = {
    "delivery_id": (("integer",), True, False, True, None), "order_id": (("integer",), True, False, True, None), "branch": (("text",), True, False, True, None),
    "driver_id": (("integer",), False, True, True, 90), "driver": (("text",), False, True, False, None), "driver_phone": (("text",), False, True, False, None),
    "address": (("text",), True, True, False, None), "left_on": (("date",), True, False, True, None), "minutes": (("integer", "number"), False, False, True, None),
    "fee": (("number",), True, False, True, None), "door_note": (("text",), False, True, False, None), "rating": (("integer", "number"), False, False, True, None),
}
POINTS_TO = {"driver_id": "It is only a number, and it still points to one person", "driver": "It is a name", "driver_phone": "It leads to one person",
             "address": "It says where a customer lives", "door_note": "Free text can hold anything, and line 4 of the file holds a phone number"}
DELIVERIES = """
CREATE SCHEMA landing;
CREATE TABLE landing.deliveries (delivery_id integer PRIMARY KEY, order_id integer NOT NULL, branch text NOT NULL, driver_id integer, left_on date NOT NULL,
    minutes integer, fee numeric(10,2) NOT NULL, rating integer);
INSERT INTO landing.deliveries VALUES (1, 11, 'Tanta', 7, '2030-01-01', 33, 20.00, 5), (2, 12, 'Alex', 8, '2030-03-01', 47, 25.00, 4), (3, 13, 'Alex', NULL, '2030-01-02', 55, 25.00, NULL),
    (4, 14, 'Tanta', 9, '2030-03-02', NULL, 20.00, 5), (5, 15, 'Tanta', 7, '2030-03-03', 35, 20.00, NULL), (6, 16, 'Alex', 8, '2030-05-31', 41, 25.00, 3);
"""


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


def need(name):
    if not Path(name).exists():
        raise RuntimeError("There is no such file here")


def program(name, folder, *words):
    """Runs one of your programs in a folder of the checker."""
    need(name)
    env = os.environ | {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    try:
        done = subprocess.run([sys.executable, str(HERE / name), *words], cwd=folder, env=env, capture_output=True, encoding="utf-8", errors="replace", timeout=30)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"{name} is still running after 30 seconds") from None
    if "Traceback" in done.stderr:
        raise RuntimeError(f"{name}: {done.stderr.strip().splitlines()[-1]}")
    return done.returncode, done.stdout + done.stderr


def look_kinds():
    need("kinds.csv")
    rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(Path("kinds.csv").read_text(encoding="utf-8", errors="replace"))) if any(cell.strip() for cell in row)]
    if not rows or rows[0] != ["change", "kind"]:
        return ["Expected : change,kind in the first line"]
    said = {row[0]: row[1].lower() for row in rows[1:] if len(row) == 2}
    problems = []
    for change, right in KINDS.items():
        if said.get(change) not in ("compatible", "breaking"):
            problems.append(f"{change}: Expected compatible or breaking. Found {said.get(change) or '(nothing)'}")
        elif said[change] != right:
            problems += [f"{change}: it is not {said[change]}", BECAUSE.get(change, "Ask what a program does that reads this file and trusts the old contract")]
    return problems


def through_gate(folder, fields, text):
    """Sends one file through your gate. Gives how it ended, what it said, and what it wrote."""
    Path(folder, "contract.json").write_text(json.dumps({"source": "tickets", "owner": "the cinema", "version": 1, "arrives": "every night", "fields": fields}), encoding="utf-8")
    Path(folder, "night.csv").write_text(text, encoding="utf-8")
    Path(folder, "out").mkdir(exist_ok=True)
    ready = Path(folder, "out", "ready.csv")
    ready.unlink(missing_ok=True)
    code, screen = program("gate.py", folder, "night.csv")
    return code, screen, list(csv.DictReader(io.StringIO(ready.read_text(encoding="utf-8")))) if ready.exists() else None


def look_gate():
    with tempfile.TemporaryDirectory() as folder:
        for title, text, good, name in FILES:
            code, screen, rows = through_gate(folder, OLD, text)
            if good and code:
                return [title, "Expected : the gate lets it through. Found : it stopped"]
            if not good and not code:
                return [title, "Expected : the gate stops, and ends with 1. Found : it let the file through"]
            if name and name not in screen:
                return [title, f"Expected : the name {name} on the screen"]
            if good:
                if rows is None:
                    return [title, "There is no out/ready.csv"]
                right = [{one["name"]: row.get(one["name"]) or "" for one in OLD} for row in csv.DictReader(io.StringIO(text))]
                if rows != right:
                    return [title, f"Expected : {right[0]}", f"Found    : {rows[0] if rows else '(nothing)'}"]
    return []


def look_compare():
    with tempfile.TemporaryDirectory() as folder:
        for title, new, right in PAIRS:
            for name, fields in (("old.json", OLD), ("new.json", new)):
                Path(folder, name).write_text(json.dumps({"source": "tickets", "owner": "the cinema", "version": 1, "arrives": "every night", "fields": fields}), encoding="utf-8")
            code, screen = program("compare.py", folder, "old.json", "new.json")
            found = [" ".join(line.split()) for line in screen.splitlines() if line.strip()]
            lost, extra = [line for line in right if line not in found], [line for line in found if line not in right]
            if lost or extra or len(found) != len(right):
                problems = [title, f"Expected : {lost[0] if lost else 'the number of lines is ' + str(len(right))}", f"Found    : {extra[0] if extra else 'the number of lines is ' + str(len(found))}"]
                if any(line.endswith(" optional") for line in lost) and any(line.startswith("OK") and line.endswith(" optional") for line in extra):
                    problems.append("It is easier for the sender. The reader trusted that there is a value, and now a cell can be empty")
                return problems
            wanted = 1 if any(line.startswith("BREAKING") for line in right) else 0
            if code != wanted:
                return [title, f"Expected : the program ends with {wanted}. Found : {code}"]
    return []


def look_deliveries():
    need("deliveries.json")
    try:
        contract = json.loads(Path("deliveries.json").read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as problem:
        return [f"This is not good JSON: {problem}"]
    if not isinstance(contract, dict) or not isinstance(contract.get("fields"), list) or not all(isinstance(one, dict) for one in contract["fields"]):
        return ["Expected : the shape of contract.json, with a list named fields"]
    for name in ("source", "owner", "arrives"):
        if not isinstance(contract.get(name), str) or not contract[name].strip():
            return [f"There is no {name}"]
    if contract.get("version") != 1 or isinstance(contract["version"], bool):
        return [f"version: Expected 1. Found {contract.get('version')}"]
    names = [one.get("name") for one in contract["fields"]]
    for name in SOURCE:
        if names.count(name) != 1:
            return [f"{name}: Expected 1 field. Found {names.count(name)}"]
    for name in names:
        if name not in SOURCE:
            return [f"{name} is not a column of the file"]
    problems = []
    for one in contract["fields"]:
        name = one["name"]
        kinds, required, personal, store, days = SOURCE[name]
        for key in ("required", "personal", "store"):
            if not isinstance(one.get(key), bool):
                problems.append(f"{name}: {key} is not decided. Expected true or false")
        if problems:
            continue
        if one.get("type") not in kinds:
            problems.append(f"{name}: type is {one.get('type')}. Expected {kinds[0]}")
        if one["required"] != required:
            problems.append(f"{name}: required is {str(one['required']).lower()}. Read again what the delivery team promises")
        if name == "fee" and one.get("unit") != "EGP":
            problems.append("fee: there is no unit. Expected EGP")
        if one["personal"] != personal:
            problems.append(f"{name}: personal is {str(one['personal']).lower()}. " + POINTS_TO.get(name, "It says nothing about one person"))
        if one["store"] != store:
            problems.append(f"{name}: store is {str(one['store']).lower()}, and " + ("a report needs it" if store else "no report asks for it"))
        if "keep_days" not in one:
            problems.append(f"{name}: keep_days is not decided")
        elif one["keep_days"] != days or isinstance(one["keep_days"], bool):
            problems.append(f"{name}: keep_days is {json.dumps(one['keep_days'])}. Expected {json.dumps(days)}")
        if one["personal"] and personal and len(str(one.get("why") or "").split()) < 3:
            problems.append(f"{name}: it is personal, and there is no why")
    return problems


def look_stored():
    """What goes through the gate, and what stays on the screen."""
    fields = [field("ticket", "integer"), field("guest", personal=True, store=False), field("born_on", "date", False, personal=True, store=False), field("price", "number"),
              field("guest_id", "integer", False, personal=True, keep_days=30), {"name": "hall", "type": "text", "required": False, "personal": False}]
    good = "ticket,guest,born_on,price,guest_id,hall,card\n1,Nobody Real,1990-01-31,70.50,44,North,0000-0000-0000-0009\n"
    with tempfile.TemporaryDirectory() as folder:
        code, screen, rows = through_gate(folder, fields, good)
        if code or not rows:
            return ["A good file with labels", "Expected : the gate lets it through"]
        for name in ("guest", "born_on", "card"):
            if name in rows[0]:
                return [f"{name} went through, and " + ("it is not in the contract" if name == "card" else "store is false")]
        if "hall" in rows[0]:
            return ["hall went through, and nobody decided store for it", "Expected : what nobody decided stays out"]
        if rows != [{"ticket": "1", "price": "70.50", "guest_id": "44"}]:
            return ["Expected : ticket, price and guest_id", f"Found    : {', '.join(rows[0])}"]
        code, more, _ = through_gate(folder, fields, good.replace("1990-01-31", "31-31-1990"))
        if not code:
            return ["A day of birth that is not a date", "Expected : the gate stops, also for a field that we do not store"]
        if any(value in screen + more for value in ("Nobody Real", "31-31-1990", "0000-0009", "1990-01-31")):
            return ["The gate prints a personal value on the screen", "Expected : the number of the line and the name of the field, and no value"]
    return []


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


def look_expire():
    name = "expire_drivers.sql"
    need(name)
    text = Path(name).read_text(encoding="utf-8", errors="replace")
    for one in re.findall(r"^\s*\\\S+", text, re.MULTILINE):
        if one.strip() not in (r"\echo", r"\set"):
            return [f"Expected : SQL only, and not {one.strip()}"]
    ours(DELIVERIES)
    rest = "SELECT delivery_id, order_id, branch, left_on, minutes, fee, rating FROM landing.deliveries ORDER BY 1"
    before = ours(rest)
    # The day of today moves on. A delivery of 2030-03-02 is 90 days old on 2030-05-31, and 91 days old on 2030-06-01.
    for today, right in (("2030-05-31", {"4": "9", "5": "7", "6": "8"}), ("2030-05-31", {"4": "9", "5": "7", "6": "8"}), ("2030-06-01", {"5": "7", "6": "8"})):
        code, _, errors = psql(HOUSE, "-q", "-v", f"today={today}", "-f", name)
        if code or "ERROR" in errors or "error:" in errors:
            return [error(errors)]
        if ours(rest) != before:
            return ["Only driver_id may change, and the rows are not the same any more"]
        found = dict(ours("SELECT delivery_id, driver_id FROM landing.deliveries WHERE driver_id IS NOT NULL"))
        if found != right:
            age = {"1": "2030-01-01", "2": "2030-03-01", "4": "2030-03-02", "5": "2030-03-03", "6": "2030-05-31"}
            stays = [one for one in found if one not in right]
            gone = [one for one in right if one not in found]
            if stays:
                return [f"Today is {today}. The delivery of {age[stays[0]]} is more than 90 days old, and it still has its driver"]
            return [f"Today is {today}. The delivery of {age[gone[0]]} is not more than 90 days old, and its driver is gone"]
    return []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    names = [one[3:].strip('"') for one in done.stdout.splitlines()]
    problems = ["Not committed : " + ", ".join(names)] if names else []
    done = subprocess.run(["git", "ls-files", "feed", "out"], capture_output=True, encoding="utf-8", errors="replace")
    if done.stdout.strip():
        problems.append("The files in feed and out hold personal data, and Git has some of them: " + done.stdout.split()[0])
    return problems


def look(*steps):
    for name, check in steps:
        try:
            problems = check()
        except RuntimeError as problem:
            problems = [str(problem)]
        show(name, problems[:6])


reader = argparse.ArgumentParser(prog="check_contract.py", description="Check the contracts of lecture twenty-eight")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("describe.py").exists():
    print("NOT READY: this is not shop-contract. Check pwd.")
    sys.exit(1)
if part == 1:
    look(("kinds.csv", look_kinds), ("gate.py", look_gate), ("compare.py", look_compare), ("Git", saved))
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
look(("deliveries.json", look_deliveries), ("gate.py", look_stored))
code, _, errors = psql("postgres", "-c", f"CREATE DATABASE {HOUSE}")
if code:
    show("new database", [error(errors)])
    finish()
try:
    look(("expire_drivers.sql", look_expire))
finally:
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {HOUSE} WITH (FORCE)")
look(("Git", saved))
finish()
