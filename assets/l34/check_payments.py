# Checks the transfers of lecture thirty-four. Run it from inside shop-payments, with .venv on and after source ../../17/shop-db/pg.env:
#   python ../check_payments.py 1
#   python ../check_payments.py 2
# It makes new databases with rows of its own, calls YOUR move(source, target) there, and removes them at the end.
# It never touches payments_app or payments_house. In part two, YOUR test makes payments_test, as conftest.py does.
# Screen output is ASCII only.
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

not_ready = []
HOUSE = f"check_payments_{os.getpid()}"

# Runs in a process of its own, in the folder of the checker: it calls move() once, and says what happened as JSON.
CALL = r'''
import json, logging, sys
from sqlalchemy import create_engine, event
logging.getLogger("psycopg").setLevel(logging.CRITICAL)
house = sys.argv[1]
source = create_engine(f"postgresql+psycopg:///{house}_app", connect_args={"options": "-c default_transaction_read_only=on"})
target = create_engine(f"postgresql+psycopg:///{house}_house")
said = {"calls": 0, "inside": False}

@event.listens_for(target, "before_cursor_execute")
def count(connection, cursor, statement, values, context, many):
    if "INSERT" in statement.upper():
        said["calls"] += 1
        said["inside"] = said["inside"] or not values

try:
    from transfers import move
    back = move(source, target)
    said["back"] = back if isinstance(back, int) else repr(back)[:60]
except Exception as error:
    said["error"] = type(error).__name__ + ": " + str(getattr(error, "orig", error)).splitlines()[0]
print("\n@@" + json.dumps(said))
'''

GOOD = '''from sqlalchemy import text

READ = text("SELECT transfer_id, sent_at, bank, amount, note FROM app.transfers")
WRITE = text("INSERT INTO house.transfers VALUES (:transfer_id, :sent_at, :bank, :amount, :note)")


def move(source, target):
    with source.connect() as reading:
        rows = [dict(row) for row in reading.execute(READ).mappings()]
    with target.begin() as writing:
        writing.execute(text("TRUNCATE house.transfers"))
        if rows:
            writing.execute(WRITE, rows)
    return len(rows)
'''
# Each one: what is broken, the words to change, and the words that go there.
BROKEN = (("writes nothing", "            writing.execute(WRITE, rows)", "            pass"),
          ("loses the last row", "writing.execute(WRITE, rows)", "writing.execute(WRITE, rows[:-1]) if rows[1:] else None"),
          ("adds 1 to every amount", "bank, amount, note FROM", "bank, amount + 1 AS amount, note FROM"),
          ("puts today in sent_at", "transfer_id, sent_at,", "transfer_id, now()::timestamp AS sent_at,"),
          ("puts one bank in every row", "sent_at, bank,", "sent_at, 'North Bank ' AS bank,"),
          ("loses the notes", "amount, note FROM", "amount, 'x' AS note FROM"),
          ("moves every transfer_id by one", "SELECT transfer_id,", "SELECT transfer_id + 1 AS transfer_id,"))


class Problem(Exception):
    pass


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        print("         " + str(line).encode("ascii", "backslashreplace").decode()[:140], flush=True)
    if problems:
        not_ready.append(name)


def finish():
    if not_ready:
        print("NOT READY: " + ", ".join(not_ready))
        sys.exit(1)
    print("READY")
    sys.exit()


def ask(database, *orders):
    """Run SQL in one database of the checker, and give back the rows of the last order."""
    import psycopg
    with psycopg.connect(dbname=database, autocommit=True, connect_timeout=10) as connection:
        for order in orders:
            cursor = connection.execute(order)
        return cursor.fetchall() if cursor.description else []


def clean_up():
    for side in ("app", "house"):
        ask("postgres", f"DROP DATABASE IF EXISTS {HOUSE}_{side} WITH (FORCE)")


def fresh(place):
    clean_up()
    for side in ("app", "house"):
        ask("postgres", f"CREATE DATABASE {HOUSE}_{side}")
        ask(f"{HOUSE}_{side}", (place / f"{side}.sql").read_text(encoding="utf-8"))


def fill(first, last, shift=0):
    """Rows that nobody has seen. Every fourth note holds the sign ', and every third one is empty."""
    ask(f"{HOUSE}_app", f"""INSERT INTO app.transfers SELECT n, timestamp '2031-03-01 08:00' + n * interval '7 minutes', (ARRAY['Hill Bank', 'Sea Bank', 'O''Neil Bank'])[1 + n % 3],
        {shift} + 100 + n * 13 % 900 + 0.05 * (n % 20), CASE WHEN n % 4 = 0 THEN 'it''s late: 50% paid' WHEN n % 3 = 0 THEN NULL ELSE 'ok' END FROM generate_series({first}, {last}) AS n""")


def rows_of(side):
    return ask(f"{HOUSE}_{side}", f"SELECT transfer_id, sent_at, bank, amount, note FROM {side}.transfers ORDER BY transfer_id")


def new_place():
    for name in ("transfers.py", "app.sql", "house.sql"):
        if not Path(name).exists():
            raise Problem(f"There is no {name} here")
    place = Path(tempfile.mkdtemp(prefix="check_payments_"))
    for file in Path(".").iterdir():
        if file.is_file() and file.suffix in (".py", ".sql", ".ini"):
            shutil.copy(file, place / file.name)
    return place


def hide(text):
    return re.sub(r"([A-Za-z]:[\\/]|/(tmp|var|home)/)[^'\"\s]*", "(a folder)", text)


def call(place):
    env = os.environ | {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    try:
        done = subprocess.run([sys.executable, "-c", CALL, HOUSE], cwd=place, env=env, capture_output=True, encoding="utf-8", errors="replace", timeout=90)
    except subprocess.TimeoutExpired:
        raise Problem("It was still running after 90 seconds. Is there a connection that you did not close?")
    if "@@" not in done.stdout:
        lines = [line.strip() for line in (done.stdout + done.stderr).splitlines() if line.strip()] or ["(nothing on the screen)"]
        raise Problem("It stopped: " + hide(lines[-1]))
    return json.loads(done.stdout.split("@@")[-1])


def went_well(said):
    if "error" in said:
        text = hide(said["error"])
        if "read-only" in text:
            raise Problem(f"It stopped: {text}\nYou wrote in the source. It is read only here")
        if "unterminated" in text or 'near "s"' in text or 'near "Neil"' in text:
            raise Problem(f"It stopped: {text}\nA note holds the sign '. The values go beside the SQL text, and not inside it")
        raise Problem("It stopped: " + text)


def compare(wanted):
    found = rows_of("house")
    if not found and wanted:
        raise Problem(f"house.transfers is empty after move(). Expected {len(wanted)} rows\nDid you commit? And did you write with the target that move() gets?")
    if len(found) != len(wanted):
        raise Problem(f"Expected {len(wanted)} rows in house.transfers. Found {len(found)}")
    for right, row in zip(wanted, found):
        for name, a, b in zip(("transfer_id", "sent_at", "bank", "amount", "note"), right, row):
            if a != b:
                raise Problem(f"Transfer {right[0]}, {name}: Expected {str(a) if isinstance(a, Decimal) else ascii(str(a))}. Found {str(b) if isinstance(b, Decimal) else ascii(str(b))}")


def moved(said, count):
    if said.get("back") != count or isinstance(said.get("back"), bool):
        raise Problem(f"move() has to return {count}, the number of rows. It gave back {said.get('back')}")


def part_one(place):
    title = "2600 new transfers, and an empty target"
    try:
        fresh(place)
        fill(1, 2600)
        said = call(place)
        went_well(said)
        compare(rows_of("app"))
        if said["inside"]:
            raise Problem("One INSERT has its values inside the SQL text. Put names like :amount there, and give the values beside it")
        if said["calls"] > 60:
            raise Problem(f"You sent {said['calls']} INSERTs for 2600 rows. Give execute() one list of rows")
        moved(said, 2600)
    except Problem as problem:
        raise Problem(f"{title}\n{problem}")


def part_two(place):
    title = "Night 1, 2600 transfers"
    try:
        part_one(place)
        title = "Night 2: 1400 new ones, one amount was changed, and one transfer is gone"
        fill(2601, 4000)
        ask(f"{HOUSE}_app", "UPDATE app.transfers SET amount = 77 WHERE transfer_id = 9", "DELETE FROM app.transfers WHERE transfer_id = 10")
        said = call(place)
        if "duplicate key" in said.get("error", ""):
            raise Problem("It stopped: " + hide(said["error"]) + "\nThe rows of last night are still there. Empty the target first")
        went_well(said)
        compare(rows_of("app"))
        moved(said, 3999)
        title = "Night 3: transfer 3500 has no amount, so the database refuses it"
        old = rows_of("house")
        ask(f"{HOUSE}_app", "UPDATE app.transfers SET amount = NULL WHERE transfer_id = 3500")
        said = call(place)
        found = rows_of("house")
        if found != old:
            raise Problem(f"The target had {len(old)} rows of last night. Now it has {len(found)}" + ("" if len(found) != len(old) else ", and they are not the same") + "\nEmpty it and fill it in one transaction, so that all of it happens or nothing")
        if "error" not in said:
            raise Problem("The night went wrong, and move() did not say so. Let the error out")
        title = "Night 4: the app has repaired it"
        ask(f"{HOUSE}_app", "UPDATE app.transfers SET amount = 12 WHERE transfer_id = 3500")
        went_well(call(place))
        compare(rows_of("app"))
    except Problem as problem:
        text = str(problem)
        raise Problem(text if text.startswith("2600") else f"{title}\n{text}")


def run_test(place):
    env = os.environ | {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    words = [sys.executable, "-m", "pytest", "test_transfers.py", "-q", "--tb=no", "-p", "no:cacheprovider"]
    try:
        done = subprocess.run(words, cwd=place, env=env, capture_output=True, encoding="utf-8", errors="replace", timeout=120)
    except subprocess.TimeoutExpired:
        raise Problem("Your test was still running after 120 seconds")
    return done.returncode, [line.strip() for line in done.stdout.splitlines() if line.strip()] or ["(nothing on the screen)"]


def the_test(place):
    if not (place / "test_transfers.py").exists():
        raise Problem("There is no test_transfers.py here")
    (place / "transfers.py").write_text(GOOD, encoding="ascii")
    code, lines = run_test(place)
    if code == 5:
        raise Problem("pytest found no test in it. The name of a test starts with test_")
    if code:
        raise Problem("It fails with a transfers.py that is right\n" + hide(next((line for line in lines if line.startswith(("FAILED", "ERROR"))), lines[-1])))
    for what, old, new in BROKEN:
        assert GOOD.count(old) == 1, what
        (place / "transfers.py").write_text(GOOD.replace(old, new), encoding="ascii")
        if run_test(place)[0] == 0:
            raise Problem(f"It passes with a transfers.py that {what}\nCompare every column of every row with what you expect")


def play(what):
    place = None
    try:
        place = new_place()
        what(place)
        return []
    except Problem as problem:
        return str(problem).splitlines()
    finally:
        clean_up()
        if place:
            shutil.rmtree(place, ignore_errors=True)


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    names = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(names[:6])] if names else []


reader = argparse.ArgumentParser(prog="check_payments.py", description="Check the transfers of lecture thirty-four")
reader.add_argument("part", type=int, choices=(1, 2), help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("databases.sql").exists():
    print("NOT READY: this is not shop-payments. Check pwd.")
    sys.exit(1)
try:
    import psycopg
    import pytest
    import sqlalchemy
except ImportError as error:
    print(f"NOT READY: this Python has no {error.name}. Type source .venv/Scripts/activate, then ask again.")
    sys.exit(1)
if not os.environ.get("PGPASSWORD"):
    print("NOT READY: this window does not know PostgreSQL. Type source ../../17/shop-db/pg.env, then ask again.")
    sys.exit(1)
try:
    ask("postgres", "SELECT 1")
except psycopg.OperationalError as error:
    print("NOT READY: PostgreSQL did not answer. " + str(error).strip().splitlines()[0].encode("ascii", "backslashreplace").decode()[:110])
    sys.exit(1)
show("transfers.py", play(part_one if part == 1 else part_two))
if part == 2:
    show("test_transfers.py", play(the_test))
show("Git", saved())
finish()
