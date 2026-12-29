"""Lecture 38 start script. Run OFF CAMERA, before recording or practising.

    python start_lecture_38.py --part 1
    python start_lecture_38.py --part 2

Run it in /c/de-course. Creates the folder lecture-38 inside the current folder
(or inside --root). Existing files are kept. Add --reset to put the files of
that part back to their initial state. Standard library only. ASCII output only.
"""
import argparse
import csv
import json
import shutil
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

FOLDER = "lecture-38"

AMOUNTS = '''"""Turn the amount text of the source into whole cents."""


def to_cents(text):
    """'45.50' becomes 4550. Anything else raises ValueError."""
    # remove the thousands separator first
    units, cents = text.split(".")
    return int(units) * 100 + int(cents)
'''

PIPELINE = '''"""Practice pipeline: extract, validate, load, report.

    python pipeline.py --table orders --day 2026-03-05
    python pipeline.py --table orders --day 2026-03-05 --from-step load

It keeps going after a failed step, like many old jobs do, so that every step
writes what happened to it. Exit code 1 means that at least one step failed.
"""
import argparse
import csv
import json
import sqlite3
import sys
import traceback
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path

from amounts import to_cents

STEPS = ["extract", "validate", "load", "report"]
CODE_VERSION = "1.8.0"
EVENTS = Path("logs") / "events.jsonl"
HISTORY = Path("logs") / "history.json"
DB = "warehouse.db"
ATTEMPTS = 3


class LoadError(Exception):
    """The load step could not finish."""


class Run:
    """Writes every event with the run id, and a heartbeat with every event."""

    def __init__(self, table, day, clock):
        self.table, self.day, self.clock = table, day, clock
        self.history = (json.loads(HISTORY.read_text(encoding="utf-8"))
                        if HISTORY.exists() else {})
        base = f"R-{day[5:7]}{day[8:10]}-{table}"
        self.run_id, number = base, 2
        while self.run_id in self.history:
            self.run_id, number = f"{base}-{number}", number + 1
        manifest = Path("incoming") / f"{table}_{day}.json"
        facts = (json.loads(manifest.read_text(encoding="utf-8"))
                 if manifest.exists() else {})
        self.record = {"run_id": self.run_id, "table": table, "day": day,
                       "status": "running", "started_at": self.now(),
                       "code_version": CODE_VERSION,
                       "export_version": facts.get("export_version"),
                       "columns": facts.get("columns"),
                       "rows": facts.get("rows")}

    def now(self):
        if self.clock is None:
            return datetime.now().isoformat(timespec="seconds")
        self.clock += timedelta(seconds=1)
        return self.clock.isoformat(timespec="seconds")

    def log(self, level, step, event, message, trace=""):
        time = self.now()
        line = {"time": time, "run_id": self.run_id, "step": step,
                "level": level, "event": event, "message": message,
                "trace": trace}
        with open(EVENTS, "a", encoding="utf-8", newline="\\n") as handle:
            handle.write(json.dumps(line) + "\\n")
        self.record["heartbeat"] = time
        self.save()
        if event != "started":
            print(f"[{level}] {step}: {message}")

    def save(self):
        self.history[self.run_id] = self.record
        HISTORY.write_text(json.dumps(self.history, indent=2) + "\\n",
                           encoding="utf-8", newline="\\n")


def read_source(table, day, attempt):
    """A small marker file makes the practice source slow or unreachable."""
    down = (Path("incoming") / f"{table}_{day}.down").exists()
    slow = (Path("incoming") / f"{table}_{day}.slow").exists()
    if down or (slow and attempt == 1):
        raise TimeoutError("source did not answer in 30 seconds")
    path = Path("incoming") / f"{table}_{day}.csv"
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def work_file(run):
    return Path("work") / f"{run.table}_{run.day}.json"


def read_work(run):
    if not work_file(run).exists():
        raise FileNotFoundError(f"no extracted rows for {run.day}")
    return json.loads(work_file(run).read_text(encoding="utf-8"))


def extract(run):
    work_file(run).unlink(missing_ok=True)
    for attempt in range(1, ATTEMPTS + 1):
        try:
            rows = read_source(run.table, run.day, attempt)
            break
        except TimeoutError:
            if attempt == ATTEMPTS:
                raise
            run.log("WARNING", "extract", "retry",
                    f"attempt {attempt} timed out, trying again")
    work_file(run).write_text(json.dumps(rows), encoding="utf-8")
    return f"finished, {len(rows)} rows"


def validate(run):
    rows = read_work(run)
    if not rows or any(not row["order_id"] for row in rows):
        raise ValueError("empty file or empty order id")
    return f"finished, {len(rows)} rows"


def load(run):
    """Replace the whole day in one transaction, so a rerun is safe."""
    try:
        values = [(row["order_id"], run.day, to_cents(row["amount"]))
                  for row in read_work(run)]
    except (ValueError, FileNotFoundError) as error:
        raise LoadError(f"could not load {run.table}") from error
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute("DELETE FROM orders WHERE order_date = ?", (run.day,))
        db.executemany("INSERT INTO orders VALUES (?, ?, ?)", values)
    return f"finished, {len(values)} rows"


def report(run):
    with closing(sqlite3.connect(DB)) as db:
        count, cents = db.execute(
            "SELECT COUNT(*), SUM(amount_cents) FROM orders "
            "WHERE order_date = ?", (run.day,)).fetchone()
    if run.table != "orders" or not count:
        raise RuntimeError(f"no loaded rows for {run.day}")
    return f"finished, {count} rows, total {cents / 100:.2f}"


def main():
    parser = argparse.ArgumentParser(description="Practice pipeline")
    parser.add_argument("--table", default="orders")
    parser.add_argument("--day", required=True)
    parser.add_argument("--from-step", choices=STEPS, default="extract")
    parser.add_argument("--clock", type=datetime.fromisoformat,
                        help="fixed start time, used by the start script only")
    options = parser.parse_args()
    run = Run(options.table, options.day, options.clock)
    actions = {"extract": extract, "validate": validate,
               "load": load, "report": report}
    failed = False
    for step in STEPS[STEPS.index(options.from_step):]:
        run.log("INFO", step, "started", "started")
        try:
            message = actions[step](run)
        except Exception as error:
            failed = True
            run.log("ERROR", step, "failed",
                    f"{type(error).__name__}: {error}", traceback.format_exc())
        else:
            run.log("INFO", step, "finished", message)
    run.record["status"] = "failed" if failed else "success"
    run.save()
    print(f"Run {run.run_id}: {run.record['status'].upper()}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
'''

DIAGNOSE = '''"""Six small questions to ask the log of a failed run."""
import re

# An exception line starts at the left edge and its name ends with Error.
EXCEPTION = re.compile(r"[\\w.]+Error(:|$)")
# Failures that can pass when the same run is tried again later.
TRANSIENT = {"TimeoutError", "ConnectionError", "ConnectionResetError"}


def events_of_run(events, run_id):
    """Return only the events that belong to one run."""
    selected = None
    # keep only the events of this run
    return selected


def first_error(events):
    """Return the earliest ERROR event, or None when there is none."""
    first = "not built yet"
    # find the error that happened before all the others
    return first


def unfinished_steps(events):
    """Return the steps that started and never finished, in order."""
    unfinished = None
    # which steps started but never finished?
    return unfinished


def root_exception(trace):
    """Return the original exception line of a chained traceback."""
    root = "not built yet"
    # the original exception is printed first
    return root


def classify(root):
    """Return TRANSIENT, PERMANENT, or UNKNOWN when there is no evidence."""
    if root is None:
        return "UNKNOWN"
    kind = "not built yet"
    # can the same run pass if we only wait?
    return kind


def make_fingerprint(root):
    """Hide the changing values, so equal failures get equal text."""
    if root is None:
        return None
    fingerprint = "not built yet"
    # hide the quoted values, then the numbers
    return fingerprint
'''

RUN_DIAGNOSIS = '''"""Diagnose one run: python run_diagnosis.py R-0305-orders"""
import json
import sys
from pathlib import Path

import diagnose

TODO = "not built yet"


def read_events():
    text = (Path("logs") / "events.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


def root_of(events, run_id):
    first = diagnose.first_error(diagnose.events_of_run(events, run_id) or [])
    if first is None or first == TODO:
        return first
    return diagnose.root_exception(first["trace"])


def main():
    if len(sys.argv) != 2:
        print("Usage: python run_diagnosis.py RUN_ID")
        return 2
    run_id, events = sys.argv[1], read_events()
    run_ids = list(dict.fromkeys(event["run_id"] for event in events))
    if run_id not in run_ids:
        print(f"No such run: {ascii(run_id)}")
        return 2
    print(f"Run         : {run_id}")
    selected = diagnose.events_of_run(events, run_id)
    if selected is None:
        print(f"Events      : {TODO}")
        return 0
    print(f"Events      : {len(selected)} of {len(events)}")
    first = diagnose.first_error(selected)
    if first is None:
        print("First error : none")
        return 0
    print("First error : " + (first if first == TODO else
                              f"{first['step']} at {first['time'][11:]}"))
    steps = diagnose.unfinished_steps(selected)
    print("Unfinished  : " + (TODO if steps is None else ", ".join(steps)))
    root = root_of(events, run_id)
    print(f"Root cause  : {root}")
    if root == TODO:
        return 0
    print(f"Kind        : {diagnose.classify(root)}")
    mark = diagnose.make_fingerprint(root)
    if mark == TODO:
        print(f"Same failure: {TODO}")
        return 0
    same = [name for name in run_ids
            if diagnose.make_fingerprint(root_of(events, name)) == mark]
    print(f"Fingerprint : {mark}")
    print(f"Same failure: {len(same)} run(s): {', '.join(same)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

INVESTIGATE = '''"""Six questions between knowing the error and recovering safely."""
from datetime import timedelta

WATCHED = ["code_version", "export_version", "columns", "rows"]
MAX_SILENCE = timedelta(minutes=30)


def last_good_run(runs, failed):
    """Return the newest successful run of the same table before the failure."""
    before = [run for run in runs if run["table"] == failed["table"]
              and run["started_at"] < failed["started_at"]]
    latest = "not built yet"
    # the newest success before the failure
    return latest


def what_changed(good, bad):
    """Return {name: (value in the good run, value in the failed run)}."""
    changed = None
    # keep only the facts that differ
    return changed


def fails(convert, text):
    """Return True when convert(text) raises ValueError."""
    try:
        convert(text)
    except ValueError:
        return True
    return False


def bad_lines(rows, convert):
    """Return the file line of every row whose amount cannot be converted."""
    bad = None
    # line 1 is the header, so the data starts at line 2
    return bad


def affected_tables(children, table):
    """Return every table that reads from this one, directly or not."""
    affected, queue = [], [table]
    while queue:
        current = queue.pop(0)
        # add the readers we have not met before
    return affected


def steps_to_rerun(steps, failed_step):
    """Return the failed step and everything after it."""
    plan = None
    # start again from the step that failed
    return plan


def is_hung(run, now):
    """A run that says running, but has been silent for too long."""
    hung = None
    # how long has this run been silent?
    return hung
'''

RUN_INVESTIGATION = '''"""Investigate one failed run: python run_investigation.py R-0305-orders"""
import csv
import json
import sys
from datetime import datetime
from pathlib import Path

import investigate
from amounts import to_cents
from pipeline import STEPS

TODO = "not built yet"
NOW = datetime.fromisoformat("2026-03-06T06:00:00")  # the morning we look


def show(values):
    return TODO if values is None else ", ".join(map(str, values)) or "none"


def first_failed_step(run_id):
    text = (Path("logs") / "events.jsonl").read_text(encoding="utf-8")
    events = [json.loads(line) for line in text.splitlines()]
    errors = [event for event in events
              if event["run_id"] == run_id and event["level"] == "ERROR"]
    return min(errors, key=lambda event: event["time"])["step"]


def main():
    if len(sys.argv) != 2:
        print("Usage: python run_investigation.py RUN_ID")
        return 2
    history = json.loads(
        (Path("logs") / "history.json").read_text(encoding="utf-8"))
    failed = history.get(sys.argv[1])
    if failed is None or failed["status"] != "failed":
        print(f"Not a failed run: {ascii(sys.argv[1])}")
        return 2
    runs = list(history.values())
    print(f"Failed run   : {failed['run_id']}")

    good = investigate.last_good_run(runs, failed)
    if good is None or good == TODO:
        print(f"Last good run: {good}")
        print(f"Changed      : {TODO if good else 'nothing to compare'}")
    else:
        print(f"Last good run: {good['run_id']}")
        changed = investigate.what_changed(good, failed)
        if changed is None:
            print(f"Changed      : {TODO}")
        for name, (old, new) in (changed or {}).items():
            print(f"Changed      : {name} {old} -> {new}")

    source = Path("incoming") / f"{failed['table']}_{failed['day']}.csv"
    if source.exists():
        with open(source, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        print("Bad lines    : "
              + show(investigate.bad_lines(rows, to_cents)))
    lineage = json.loads(
        (Path("data") / "lineage.json").read_text(encoding="utf-8"))
    affected = investigate.affected_tables(lineage, failed["table"])
    if not affected and lineage.get(failed["table"]):
        affected = None  # it has readers, so the function is not finished
    print("Affected     : " + show(affected))
    print("Rerun plan   : " + show(investigate.steps_to_rerun(
        STEPS, first_failed_step(failed["run_id"]))))
    timed = [{**run, "heartbeat": datetime.fromisoformat(run["heartbeat"])}
             for run in runs]
    hung = [investigate.is_hung(run, NOW) for run in timed]
    print("Hung runs    : " + show(None if None in hung else [
        run["run_id"] for run, flag in zip(runs, hung) if flag]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

# Typing settings for the recording: the editor adds nothing by itself.
SETTINGS = '''{
  "editor.quickSuggestions": {"other": "off", "comments": "off", "strings": "off"},
  "editor.suggestOnTriggerCharacters": false,
  "editor.acceptSuggestionOnEnter": "off",
  "editor.parameterHints.enabled": false,
  "editor.inlineSuggest.enabled": false,
  "editor.autoClosingBrackets": "never",
  "editor.autoClosingQuotes": "never",
  "editor.formatOnSave": false,
  "files.autoSave": "off"
}
'''

SHARED = {"pipeline.py": PIPELINE, "amounts.py": AMOUNTS,
          ".vscode/settings.json": SETTINGS}
FILES = {1: {"diagnose.py": DIAGNOSE, "run_diagnosis.py": RUN_DIAGNOSIS},
         2: {"investigate.py": INVESTIGATE,
             "run_investigation.py": RUN_INVESTIGATION}}

LINEAGE = {"orders": ["daily_sales", "customer_value"],
           "customers": ["customer_value"],
           "daily_sales": ["finance_report"],
           "customer_value": ["finance_report", "campaign_list"]}
PRICES = ["45.50", "120.00", "89.75", "15.25", "230.00", "64.99"]
# day -> (export version, number of rows, {row number: amount text})
DAYS = {"2026-03-03": (4, 198, {}),
        "2026-03-04": (4, 200, {}),
        "2026-03-05": (5, 204, {23: "1,250.00", 87: "2,400.00",
                                150: "1,075.50"}),
        "2026-03-06": (5, 201, {41: "3,900.00", 160: "1,120.25"})}


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_incoming(folder):
    incoming = folder / "incoming"
    incoming.mkdir(parents=True, exist_ok=True)
    for day, (version, count, special) in DAYS.items():
        with open(incoming / f"orders_{day}.csv", "w", newline="",
                  encoding="utf-8") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["order_id", "customer_id", "amount"])
            for n in range(1, count + 1):
                writer.writerow([f"O-{day[8:]}{n:03}", f"C-{n * 7 % 40 + 1:03}",
                                 special.get(n, PRICES[n % 6])])
        write_text(incoming / f"orders_{day}.json", json.dumps(
            {"export_version": version, "columns": 3, "rows": count}) + "\n")
    write_text(incoming / "orders_2026-03-05.slow", "")
    write_text(incoming / "customers_2026-03-05.down", "")


def make_history(folder):
    """Really run the pipeline five times, with a fixed clock."""
    for name in ("logs", "work"):
        shutil.rmtree(folder / name, ignore_errors=True)
        (folder / name).mkdir(parents=True)
    database = folder / "warehouse.db"
    database.unlink(missing_ok=True)
    with closing(sqlite3.connect(database)) as db, db:
        db.execute("CREATE TABLE orders (order_id TEXT PRIMARY KEY, "
                   "order_date TEXT NOT NULL, amount_cents INTEGER NOT NULL)")
    for table, day in [("orders", "2026-03-03"), ("orders", "2026-03-04"),
                       ("orders", "2026-03-05"), ("customers", "2026-03-05"),
                       ("orders", "2026-03-06")]:
        subprocess.run([sys.executable, "-B", "pipeline.py", "--table", table,
                        "--day", day, "--clock", f"{day}T02:00:00"],
                       cwd=folder, stdout=subprocess.DEVNULL)
    events = folder / "logs" / "events.jsonl"
    lines = events.read_text(encoding="utf-8").splitlines()
    lines.sort(key=lambda line: json.loads(line)["time"])  # one shared log
    write_text(events, "\n".join(lines) + "\n")
    # A process that was killed never writes its end: only the history shows it.
    path = folder / "logs" / "history.json"
    history = json.loads(path.read_text(encoding="utf-8"))
    history["R-0306-customers"] = {
        **history["R-0305-customers"], "run_id": "R-0306-customers",
        "day": "2026-03-06", "status": "running",
        "started_at": "2026-03-06T02:00:01", "heartbeat": "2026-03-06T02:00:02"}
    write_text(path, json.dumps(history, indent=2) + "\n")


def prepare_part(folder, part, reset=False, quiet=False):
    """Write the files of one part. Returns the lecture folder."""
    say = (lambda text: None) if quiet else print
    folder.mkdir(parents=True, exist_ok=True)
    first_time = not all((folder / name).exists() for name in FILES[part])
    for name, text in {**SHARED, **FILES[part]}.items():
        path = folder / name
        if path.exists() and not reset:
            say(f"kept  {name}")
            continue
        write_text(path, text)
        say(f"wrote {name}")
    if reset or first_time:  # runs made in part one must not shift part two
        write_incoming(folder)
        write_text(folder / "data" / "lineage.json",
                   json.dumps(LINEAGE, indent=2) + "\n")
        make_history(folder)
        say("wrote incoming/, data/, work/, logs/ and warehouse.db")
    else:
        say("kept  logs/ and warehouse.db")
    return folder


def main():
    parser = argparse.ArgumentParser(description="Prepare lecture 38")
    parser.add_argument("--part", type=int, choices=[1, 2], required=True)
    parser.add_argument("--root", default=".", help="folder that holds lecture-38")
    parser.add_argument("--reset", action="store_true",
                        help="overwrite this part with its initial state")
    options = parser.parse_args()
    prepare_part(Path(options.root) / FOLDER, options.part, options.reset)
    print(f"Ready: cd {FOLDER}")


if __name__ == "__main__":
    main()
