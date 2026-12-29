# Checks the refunds of lecture thirty-five. Run it from inside shop-daily, with .venv on and after source ../../17/shop-db/pg.env:
#   python ../check_daily.py 1
#   python ../check_daily.py 2
# It makes new databases with rows of its own, calls the functions of YOUR refunds.py there, and removes them at the end.
# It never touches daily_app or daily_house. While it runs, time.sleep() does not wait: the checker only writes down how long you asked for.
# Screen output is ASCII only.
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from decimal import Decimal
from pathlib import Path

not_ready = []
HOUSE = f"check_daily_{os.getpid()}"

# Runs in a process of its own, in the folder of the checker: it calls one function once, and says what happened as JSON.
CALL = r'''
import json, logging, sys, time
from datetime import date
from sqlalchemy import create_engine
logging.getLogger("psycopg").setLevel(logging.CRITICAL)
house, name, days = sys.argv[1], sys.argv[2], [date.fromisoformat(day) for day in sys.argv[3:]]
source = create_engine(f"postgresql+psycopg:///{house}_app", connect_args={"options": "-c default_transaction_read_only=on"})
target = create_engine(f"postgresql+psycopg:///{house}_house")
said = {"waits": []}

class TooLong(BaseException):
    pass

def sleep(seconds):
    said["waits"].append(round(float(seconds), 3))
    if len(said["waits"]) > 30:
        raise TooLong("it waited more than 30 times, and it never gave up")

time.sleep = sleep
try:
    import refunds
    back = getattr(refunds, name)(*days, source, target)
    said["back"] = back if isinstance(back, int) else [str(day) for day in back] if isinstance(back, (list, tuple, set)) else repr(back)[:60]
except (Exception, TooLong) as error:
    said["error"] = type(error).__name__ + ": " + (str(getattr(error, "orig", error)).splitlines() or [""])[0]
print("\n@@" + json.dumps(said))
'''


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
    """New databases, with messages that nobody has seen. They arrive from 10 to 16 March 2031, and nothing arrives on the 13th."""
    clean_up()
    for side in ("app", "house"):
        ask("postgres", f"CREATE DATABASE {HOUSE}_{side}")
        ask(f"{HOUSE}_{side}", (place / f"{side}.sql").read_text(encoding="utf-8"))
    send = """INSERT INTO app.refund_messages SELECT (SELECT coalesce(max(number), 0) FROM app.refund_messages) + row_number() OVER (ORDER BY n), n,
        timestamp '2031-03-{of} 09:00' + n * interval '1 minute', timestamp '2031-03-{on} 10:00' + n * interval '1 minute', {amount}, {reason} FROM generate_series({first}, {last}, {step}) AS n"""
    for of, on, first, last, step, amount, reason in (
            ("10", 10, 1, 240, 1, "30 + n * 17 % 300 + 0.25", "CASE WHEN n % 3 = 0 THEN 'it''s broken' WHEN n % 3 = 1 THEN 'late: 50%' END"),
            ("10", 10, 6, 240, 6, "20 + n * 17 % 300", "'counted again'"),
            ("08", 11, 241, 260, 1, "70 + n", "NULL"),
            ("11", 11, 261, 420, 1, "15 + n % 90", "'ok'"),
            ("10", 11, 20, 60, 40, "45", "'paid in part'"),
            ("11", 12, 421, 440, 1, "33", "'a day late'"),
            ("12", 12, 441, 560, 1, "12 + n % 50", "'ok'"),
            ("14", 14, 561, 640, 1, "CASE WHEN n <> 600 THEN 9 + n % 70 END", "'ok'"),
            ("15", 15, 641, 720, 1, "8 + n % 70", "'ok'"),
            ("16", 16, 721, 760, 1, "21", "'ok'")):
        ask(f"{HOUSE}_app", send.format(of=of, on=on, first=first, last=last, step=step, amount=amount, reason=reason))


def truth(*days):
    """What the target has to hold when these days have been loaded, each one of them once or more."""
    newest = "SELECT DISTINCT ON (refund_id) refund_id, number, refunded_at, amount, reason FROM app.refund_messages WHERE extract(day FROM sent_at) IN (" + ", ".join(map(str, days)) + ") ORDER BY refund_id, number DESC"
    return ask(f"{HOUSE}_app", newest), ask(f"{HOUSE}_app", f"SELECT refunded_at::date AS day, count(*), sum(amount) FROM ({newest}) AS newest GROUP BY 1 ORDER BY 1")


def target():
    return (ask(f"{HOUSE}_house", "SELECT refund_id, number, refunded_at, amount, reason FROM house.refunds ORDER BY refund_id"),
            ask(f"{HOUSE}_house", "SELECT day, refunds, money FROM house.refund_days ORDER BY day"))


def cut(table, times, what):
    """Something goes wrong in the next writes of this table: the connection breaks, or the database refuses the rows."""
    ask(f"{HOUSE}_house", f"""CREATE SCHEMA IF NOT EXISTS practice; DROP SEQUENCE IF EXISTS practice.tries; CREATE SEQUENCE practice.tries;
        CREATE OR REPLACE FUNCTION practice.cut() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN
        IF nextval('practice.tries') <= {times} THEN {what} END IF; RETURN NULL; END $$;
        DROP TRIGGER IF EXISTS cut ON house.refunds; DROP TRIGGER IF EXISTS cut ON house.refund_days;
        CREATE TRIGGER cut BEFORE INSERT OR UPDATE ON {table} FOR EACH STATEMENT EXECUTE FUNCTION practice.cut();""")


BREAK = "PERFORM pg_terminate_backend(pg_backend_pid()); PERFORM pg_sleep(1);"
REFUSE = "RAISE EXCEPTION 'the checker refuses this total' USING ERRCODE = 'check_violation';"


def tries():
    return ask(f"{HOUSE}_house", "SELECT CASE WHEN is_called THEN last_value ELSE 0 END FROM practice.tries")[0][0]


def new_place():
    for name in ("refunds.py", "app.sql", "house.sql"):
        if not Path(name).exists():
            raise Problem(f"There is no {name} here")
    place = Path(tempfile.mkdtemp(prefix="check_daily_"))
    for file in Path(".").iterdir():
        if file.is_file() and file.suffix in (".py", ".sql"):
            shutil.copy(file, place / file.name)
    return place


def hide(text):
    return re.sub(r"([A-Za-z]:[\\/]|/(tmp|var|home)/)[^'\"\s]*", "(a folder)", text)


def call(place, name, *days):
    env = os.environ | {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    words = [sys.executable, "-c", CALL, HOUSE, name, *(f"2031-03-{day}" for day in days)]
    try:
        done = subprocess.run(words, cwd=place, env=env, capture_output=True, encoding="utf-8", errors="replace", timeout=90)
    except subprocess.TimeoutExpired:
        raise Problem("It was still running after 90 seconds. Does it try for ever, or is there a connection that you did not close?")
    if "@@" not in done.stdout:
        lines = [line.strip() for line in (done.stdout + done.stderr).splitlines() if line.strip()] or ["(nothing on the screen)"]
        raise Problem("It stopped: " + hide(lines[-1]))
    return json.loads(done.stdout.split("@@")[-1])


def went_well(said):
    if "error" in said:
        text = hide(said["error"])
        hint = ""
        if "read-only" in text:
            hint = "\nYou wrote in the source. It is read only here"
        elif "duplicate key" in text:
            hint = "\nThis refund is there already, from an older message. Change it, and do not write it a second time"
        elif "unterminated" in text or 'near "s"' in text:
            hint = "\nA reason holds the sign '. The values go beside the SQL text, and not inside it"
        raise Problem("It stopped: " + text + hint)


def shown(value):
    return str(value) if isinstance(value, (int, Decimal, date)) else ascii(value)


def compare(wanted, totals=False):
    right, found = wanted[0], target()
    if [row[0] for row in right] != [row[0] for row in found[0]]:
        if not found[0]:
            raise Problem(f"house.refunds is empty. Expected {len(right)} refunds\nDid you commit? And did you write with the target that one_day gets?")
        lost, more = sorted({row[0] for row in right} - {row[0] for row in found[0]}), sorted({row[0] for row in found[0]} - {row[0] for row in right})
        raise Problem(f"Expected {len(right)} refunds in house.refunds. Found {len(found[0])}\n" + (f"Refund {lost[0]} is missing" if lost else f"Refund {more[0]} should not be there"))
    for good, row in zip(right, found[0]):
        for name, a, b in zip(("refund_id", "number", "refunded_at", "amount", "reason"), good, row):
            if a != b:
                raise Problem(f"Refund {good[0]}, {name}: Expected {shown(a)}. Found {shown(b)}" + ("\nThe biggest number is the newest message" if name == "number" else ""))
    if totals:
        ours = {day: rest for day, *rest in found[1]}
        for day, *rest in wanted[1]:
            if ours.get(day) != rest:
                has = f"Found {ours[day][0]} refunds, {ours[day][1]}" if day in ours else "It is not there"
                raise Problem(f"house.refund_days, {day}: Expected {rest[0]} refunds, {rest[1]}. {has}")
        if len(ours) != len(wanted[1]):
            raise Problem(f"house.refund_days has {len(ours)} days. Expected {len(wanted[1])}")


def same(old, why):
    new = target()
    for name, a, b in zip(("house.refunds", "house.refund_days"), old, new):
        if a != b:
            raise Problem(f"{name} had {len(a)} rows. Now it has {len(b)}" + (", and they are not the same" if len(a) == len(b) else "") + "\n" + why)


def gave(said, right):
    back = said.get("back")
    if isinstance(back, bool) or back != right:
        raise Problem(f"It has to return {right}. It gave back {back}")


def steps(place, plan, totals):
    """plan: a title, the day to run, the days that are loaded after it, and what one_day has to return."""
    for title, day, loaded, count in plan:
        try:
            said = call(place, "one_day", day)
            went_well(said)
            compare(truth(*loaded), totals)
            gave(said, count)
        except Problem as problem:
            raise Problem(f"{title}\n{problem}")


NIGHTS = [("10 March, 240 refunds, and 40 of them came twice", 10, (10,), 240),
          ("10 March, run a second time", 10, (10,), 240),
          ("11 March: new refunds, and two old ones with a new amount", 11, (10, 11), 182),
          ("12 March: 20 of its refunds are from the day before", 12, (10, 11, 12), 140),
          ("13 March: nothing arrived", 13, (10, 11, 12), 0)]


def part_one(place):
    fresh(place)
    steps(place, NIGHTS, False)


def part_two(place):
    fresh(place)
    steps(place, NIGHTS + [("10 March again, after the newer days", 10, (10, 11, 12), 240)], True)
    title = "14 March: refund 600 has no amount, so the database refuses it"
    try:
        old = target()
        cut("house.refunds", 0, "NULL;")
        said = call(place, "one_day", 14)
        same(old, "All of the day happens, or nothing. And no refund is left out in silence")
        if "error" not in said:
            raise Problem("The day went wrong, and one_day did not say so. Let the error out")
        if said["waits"]:
            raise Problem(f"It waited, and tried again {len(said['waits'])} times. A row that was refused is refused each time\nTry again only when the connection breaks")
        title = "15 March: the database refuses the total"
        cut("house.refund_days", 99, REFUSE)
        said = call(place, "one_day", 15)
        if "error" not in said:
            raise Problem("The total was refused, and one_day did not say so. Does it write in house.refund_days?")
        same(old, "The refunds and the total go in one transaction: both of them, or nothing")
        title = "15 March: the connection breaks three times"
        cut("house.refunds", 3, BREAK)
        said = call(place, "one_day", 15)
        if "error" in said:
            raise Problem(f"It stopped: {hide(said['error'])}\nIt gave up too early, after try {tries()}. Try 4 was going to work")
        if len(said["waits"]) != 3 or not 0 < said["waits"][0] < said["waits"][1] < said["waits"][2]:
            raise Problem(f"Wait before each new try, and each time longer. You asked for these seconds: {said['waits']}")
        compare(truth(10, 11, 12, 15), True)
        gave(said, 80)
        title = "16 March: the connection breaks each time"
        old = target()
        cut("house.refunds", 999, BREAK)
        said = call(place, "one_day", 16)
        if "error" not in said:
            raise Problem("No try worked, and one_day did not say so. Let the last error out")
        if "never gave up" in said["error"] or tries() > 5:
            raise Problem("It tried more than five times. Give up after the fifth one, and let the error out")
        same(old, "Nothing of this day was loaded, so nothing may change")
        title = "backfill, 10 to 16 March, on an empty target"
        fresh(place)
        said = call(place, "backfill", 10, 16)
        went_well(said)
        compare(truth(10, 11, 12, 15, 16), True)
        if [day[:10] for day in said["back"]] != ["2031-03-14"] if isinstance(said["back"], list) else True:
            raise Problem(f"It has to return a list with one day, 2031-03-14. It gave back {said['back']}")
        title = "backfill, only 12 March"
        said = call(place, "backfill", 12, 12)
        went_well(said)
        compare(truth(10, 11, 12, 15, 16), True)
        gave(said, [])
    except Problem as problem:
        raise Problem(f"{title}\n{problem}")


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


reader = argparse.ArgumentParser(prog="check_daily.py", description="Check the refunds of lecture thirty-five")
reader.add_argument("part", type=int, choices=(1, 2), help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("databases.sql").exists():
    print("NOT READY: this is not shop-daily. Check pwd.")
    sys.exit(1)
try:
    import psycopg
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
show("refunds.py", play(part_one if part == 1 else part_two))
show("Git", saved())
finish()
