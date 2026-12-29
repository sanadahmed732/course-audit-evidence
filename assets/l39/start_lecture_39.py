"""Lecture 39 start script. Run it ONCE, OFF CAMERA, before page p01.

    python start_lecture_39.py

Run it in /c/de-course. Creates the source tree of the project in the folder
lecture-39: code only, no data, no database and no runs. Both parts of the
lecture work in this one folder, so it is never run again between them.

It refuses to touch an existing project. --reset deletes the whole project and
starts again from page p01. Standard library only. ASCII output only.
"""
import argparse
import shutil
import sys
from pathlib import Path

FOLDER = "lecture-39"
FILES = {}

FILES['ingest.py'] = r'''"""Part one: the six decisions that bring the orders in safely."""

RETRY_STATUS = {429, 500, 502, 503, 504}
MAX_ATTEMPTS = 4


def collect(get_page):
    """Read every page of the answer. Returns (rows, number of pages)."""
    rows, cursor, pages = [], 0, 0
    while cursor is not None:
        page = get_page(cursor)
        pages += 1
        cursor = None  # stop here, unless the page names a next one
        # keep the rows, then follow the next page
    return rows, pages


def should_retry(status, attempt):
    """Return True when the same request deserves another attempt."""
    retry = False
    # a temporary answer, and attempts are left
    return retry


def land(path, text):
    """Save the raw answer. A half-written file must never look finished."""
    temporary = path.with_suffix(".tmp")
    # write beside it first, then swap in one move


def split(rows, problems_of):
    """Return (clean rows, quarantined rows). Every row goes to one side."""
    clean, quarantine = [], []
    for row in rows:
        problems = problems_of(row)
        # choose the side, and keep the reasons with the row
    return clean, quarantine


def is_newer(row, known):
    """known is the time we already have for this order, or None."""
    newer = None
    # write it when it is new to us, or changed after our copy
    return newer


def next_mark(mark, rows):
    """Return the mark to start from next time. It never moves back."""
    new_mark = None
    # the newest time we have ever seen
    return new_mark
'''

FILES['guard.py'] = r'''"""Part two: the six guards that keep the pipeline safe on a bad day.

A guard that is not written yet returns None, and the pipeline ignores it.
"""
from datetime import timedelta

MAX_REJECT_SHARE = 0.20
MAX_AGE = timedelta(hours=36)


def first_step(batch, fresh):
    """Return the step to start from: extract, or check for a landed batch."""
    first = None
    # was this day landed before, and never loaded?
    return first


def compare_columns(agreed, arrived):
    """Return (agreed columns that are missing, columns nobody agreed on)."""
    missing = extra = None
    # look in both directions
    return missing, extra


def too_many_rejected(total, rejected):
    """Return True when the batch itself looks broken."""
    too_many = None
    # an empty batch is fine, a mostly bad batch is not
    return too_many


def differences(source, target):
    """Return the keys that are missing, extra, or different."""
    wrong = None
    # look at the keys of both sides together
    return wrong


def days_to_run(calendar, finished):
    """Return the days that never succeeded, oldest first."""
    todo = None
    # a failed day is still waiting
    return todo


def is_healthy(status, age, wrong):
    """Healthy means fresh data, a good last run, and nothing wrong."""
    healthy = None
    # three questions, one answer
    return healthy
'''

FILES['pipeline.py'] = r'''"""Reliable ingestion pipeline for the shop orders.

    python pipeline.py --day 2026-04-01
    python pipeline.py --day 2026-04-05 --fresh       (ignore the landed batch)
    python pipeline.py --day 2026-04-04 --dry-run     (look, save nothing)
    python pipeline.py --catch-up 2026-04-09          (every day still waiting)

Steps: extract, land, contract, check, gate, load, mark.
Exit code 0 means success, 1 means that the day was not loaded.
"""
import argparse
import hashlib
import json
import os
import sys
import time
from contextlib import closing
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import ProxyHandler, build_opener

import contract
import guard
import ingest
import store
from practice_api import open_api

LANDING = Path("landing")
STATUSES = {"new", "paid", "shipped", "cancelled"}
OPENER = build_opener(ProxyHandler({}))  # the API is on this computer


class StopRun(Exception):
    """A step decided that this run must not go on."""


def say(level, step, text):
    print(f"[{level}] {step}: {text}", flush=True)


def ask(address, path, **query):
    with OPENER.open(f"{address}{path}?{urlencode(query)}",
                     timeout=30) as answer:
        return json.load(answer)


def problems_of(row):
    """Return the reasons why one row cannot be loaded."""
    problems = [f"missing_{name}" for name in
                ("order_id", "customer_id", "updated_at") if not row.get(name)]
    try:
        if Decimal(row.get("amount", "")) <= 0:
            problems.append("amount_not_positive")
    except InvalidOperation:
        problems.append("amount_not_a_number")
    if row.get("status") not in STATUSES:
        problems.append("unknown_status")
    return problems


def extract(day, since):
    """Read all the pages, and prove that no row is missing."""
    total = 0

    def get_page(cursor):
        nonlocal total
        attempt = 1
        while True:
            try:
                page = ask(address, "/orders", day=day, since=since,
                           cursor=cursor)
                total = page["total"]
                return page
            except HTTPError as error:
                error.close()
                if not ingest.should_retry(error.code, attempt):
                    raise StopRun(f"HTTP {error.code}, gave up after "
                                  f"{attempt} attempt(s)") from error
                wait = 2 ** (attempt - 1)
                say("WARNING", "extract", f"HTTP {error.code}, attempt "
                    f"{attempt}, next one in {wait}s")
                time.sleep(wait)
                attempt += 1

    with open_api() as address:
        rows, pages = ingest.collect(get_page)
    if len(rows) != total:
        raise StopRun(f"got {len(rows)} of {total} rows")
    say("INFO", "extract", f"{len(rows)} rows in {pages} page(s)")
    return rows


def land(db, run_id, day, rows):
    LANDING.mkdir(exist_ok=True)
    path = LANDING / f"run_{run_id:03}_{day}.json"
    text = json.dumps(rows, indent=1) + "\n"
    ingest.land(path, text)
    if not path.exists():
        raise StopRun("not built yet")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    with db:
        db.execute("INSERT INTO batches VALUES (?, ?, ?, ?, 'landed')",
                   (run_id, day, path.as_posix(), digest))
    say("INFO", "land", path.as_posix())


def read_landed(batch):
    data = Path(batch["file"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != batch["sha256"]:
        raise StopRun(f"{batch['file']} was changed after landing")
    return json.loads(data)


def follow_contract(rows):
    agreed = contract.read()
    rows = [contract.translate(row, agreed["renamed"]) for row in rows]
    arrived = set().union(*rows)
    missing, extra = guard.compare_columns(set(agreed["columns"]), arrived)
    if rows and missing:
        raise StopRun(f"missing {', '.join(missing)}; "
                      f"new {', '.join(extra) or 'none'}")
    if extra:
        say("WARNING", "contract", f"new columns: {', '.join(extra)}")
    return rows


def check(rows):
    clean, rejected = ingest.split(rows, problems_of)
    if len(clean) + len(rejected) != len(rows):
        raise StopRun(f"{len(clean) + len(rejected)} of {len(rows)} rows "
                      "accounted for")
    say("INFO", "check", f"{len(clean)} accepted, {len(rejected)} quarantined")
    return clean, rejected


def load(db, clean, rejected):
    written = 0
    for row in clean:
        newer = ingest.is_newer(row, store.known_time(db, row["order_id"]))
        if newer is None:
            raise StopRun("not built yet")
        if newer:
            store.upsert(db, row)
            written += 1
    for row in rejected:
        store.put_aside(db, row)
    say("INFO", "load", f"{written} written, {len(clean) - written} skipped")


def run_day(day, fresh=False, crash_after=None):
    """Run one day. Returns True when the day is loaded."""
    with closing(store.connect()) as db:
        mark = store.get_fact(db, "mark", store.FIRST_MARK)
        batch = store.last_batch(db, day)
        run_id = store.start_run(db, day)
        print(f"Run {run_id} for {day}", flush=True)
        step = "extract"
        try:
            if guard.first_step(batch, fresh) == "check":
                say("INFO", "resume", f"rows of run {batch['run_id']}, "
                    "the source is not asked again")
                rows, source_run = read_landed(batch), batch["run_id"]
            else:
                rows, source_run = extract(day, store.since(mark)), run_id
                step = "land"
                land(db, run_id, day, rows)
                if crash_after == "land":
                    say("WARNING", "practice", "power cut after land")
                    os._exit(1)
            step = "contract"
            rows = follow_contract(rows)
            step = "check"
            clean, rejected = check(rows)
            step = "gate"
            if guard.too_many_rejected(len(rows), len(rejected)):
                raise StopRun(f"{len(rejected)} of {len(rows)} rejected, "
                              f"limit is {guard.MAX_REJECT_SHARE:.0%}")
            with db:  # rows, mark and status are saved together, or not at all
                step = "load"
                load(db, clean, rejected)
                step = "mark"
                new_mark = ingest.next_mark(mark, rows)
                if new_mark is None:
                    raise StopRun("not built yet, the load is rolled back")
                store.set_fact(db, "mark", new_mark)
                db.execute("UPDATE batches SET status = 'loaded' "
                           "WHERE run_id = ?", (source_run,))
                store.end_run(db, run_id, "success")
            say("INFO", "mark", new_mark)
        except StopRun as error:
            say("ERROR", step, error)
            with db:
                store.end_run(db, run_id, "failed", f"{step}: {error}")
            print(f"Run {run_id}: FAILED")
            return False
    print(f"Run {run_id}: SUCCESS")
    return True


def dry_run(day):
    """Show what a run would do. Nothing is saved, and no run is counted."""
    print(f"Dry run for {day}, nothing is saved")
    with closing(store.connect()) as db:
        mark = store.get_fact(db, "mark", store.FIRST_MARK)
    try:
        check(follow_contract(extract(day, store.since(mark))))
    except StopRun as error:
        say("ERROR", "dry run", error)
        return False
    return True


def catch_up(until):
    with closing(store.connect()) as db:
        finished = store.finished_days(db)
    if not finished:
        print("Load a first day with --day before catching up")
        return False
    current, calendar = date.fromisoformat(min(finished)), []
    while current <= date.fromisoformat(until):
        calendar.append(current.isoformat())
        current += timedelta(days=1)
    todo = guard.days_to_run(calendar, finished)
    if todo is None:
        print("Catch up: not built yet")
        return False
    print(f"Days waiting: {' '.join(todo) or 'none'}")
    # The days depend on each other, so stop at the first one that fails.
    return all(run_day(day) for day in todo)


def main():
    parser = argparse.ArgumentParser(description="Shop orders pipeline")
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("--day")
    what.add_argument("--catch-up", metavar="DAY")
    parser.add_argument("--fresh", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--crash-after", choices=["land"],
                        help="practice only: stop like a power cut")
    options = parser.parse_args()
    if options.catch_up:
        done = catch_up(options.catch_up)
    elif options.dry_run:
        done = dry_run(options.day)
    else:
        done = run_day(options.day, options.fresh, options.crash_after)
    return 0 if done else 1


if __name__ == "__main__":
    sys.exit(main())
'''

FILES['practice_api.py'] = r'''"""The shop API of this project. It runs on this computer only.

pipeline.py and reconcile.py open it by themselves on a free local port and
close it when they finish, so no second terminal is needed.

    python practice_api.py --fix 2026-04-05    (the shop team repairs that day)
"""
import argparse
import json
import sys
import threading
from contextlib import contextmanager
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from socketserver import TCPServer, ThreadingMixIn
from urllib.parse import parse_qs, urlsplit

PAGE_SIZE = 50
FIXED = Path("source") / "fixed_days.json"
PRICES = ["45.50", "120.00", "89.75", "15.25", "230.00", "64.99"]
STATUSES = ["paid", "shipped", "new"]
# day -> number of new orders
NEW_ORDERS = {"2026-04-01": 120, "2026-04-02": 40, "2026-04-03": 45,
              "2026-04-04": 50, "2026-04-05": 60, "2026-04-06": 30,
              "2026-04-07": 35, "2026-04-08": 55, "2026-04-09": 42}
RENAME_DAY = "2026-04-04"   # from this day the API says total, not amount
BROKEN_DAY = "2026-04-05"   # half of the new amounts are negative
BUSY_DAYS = {"2026-04-01", "2026-04-08"}   # page two answers 503 once
SILENT_DAY = "2026-04-06"   # one hard delete, one edit without a new time


def fixed_days():
    if not FIXED.exists():
        return []
    return json.loads(FIXED.read_text(encoding="utf-8"))


def orders_on(day):
    """The orders table of the shop, as it looks at the end of one day."""
    table, number = {}, 1000
    for current, count in NEW_ORDERS.items():
        if current > day:
            break
        start = datetime.fromisoformat(f"{current}T08:00:00")
        first = number + 1
        for _ in range(count):
            number += 1
            moment = start + timedelta(minutes=7 * (number - first))
            table[f"O-{number}"] = {
                "order_id": f"O-{number}",
                "customer_id": f"C-{number * 7 % 60 + 1:03}",
                "amount": PRICES[number % 6], "status": STATUSES[number % 3],
                "updated_at": moment.isoformat()}
        change(table, current)
    return table


def change(table, day):
    """What happened to the shop's orders on each day, besides new ones."""
    def edit(key, time, **values):
        table[key].update(values, updated_at=f"{day}T{time}")

    if day == "2026-04-01":
        table["O-1014"]["amount"] = "-45.50"
        table["O-1039"]["customer_id"] = ""
        table["O-1071"]["status"] = "payed"
        table["O-1098"]["amount"] = "12,50"
    if day == "2026-04-02":
        edit("O-1014", "09:10:00", amount="45.50")      # the shop fixed it
        edit("O-1020", "11:30:00", status="shipped")
        edit("O-1055", "12:45:00", status="cancelled")
        # A late commit: stamped yesterday, visible only today.
        table["O-1121"]["updated_at"] = "2026-04-01T21:50:00"
    if day == "2026-04-03":
        edit("O-1130", "10:00:00", status="shipped")
    if day == BROKEN_DAY:
        for number in range(1256, 1316, 2):
            key = f"O-{number}"
            if day in fixed_days():
                edit(key, "16:00:00")
            else:
                table[key]["amount"] = "-" + table[key]["amount"]
    if day == SILENT_DAY:
        del table["O-1007"]
        table["O-1033"]["amount"] = "99.00"


class Shop(BaseHTTPRequestHandler):
    busy = set()

    def log_message(self, *_):
        """Keep the console quiet."""

    def answer(self, status, body):
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parts = urlsplit(self.path)
        query = {name: values[0] for name, values
                 in parse_qs(parts.query).items()}
        day = query["day"]
        rows = sorted(orders_on(day).values(),
                      key=lambda row: (row["updated_at"], row["order_id"]))
        rows = [row for row in rows
                if row["updated_at"] > query.get("since", "")]
        if day >= RENAME_DAY:
            rows = [{("total" if name == "amount" else name): value
                     for name, value in row.items()} for row in rows]
        if parts.path == "/snapshot":
            return self.answer(200, {"items": rows})
        cursor = int(query["cursor"])
        if day in BUSY_DAYS and cursor == PAGE_SIZE and day not in self.busy:
            self.busy.add(day)
            return self.answer(503, {"error": "busy, try again"})
        end = cursor + PAGE_SIZE
        return self.answer(200, {
            "total": len(rows), "items": rows[cursor:end],
            "next": end if end < len(rows) else None})


class Server(ThreadingMixIn, TCPServer):
    daemon_threads = True


@contextmanager
def open_api():
    """Start the shop API and give back its address."""
    server = Server(("127.0.0.1", 0), Shop)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


def main():
    parser = argparse.ArgumentParser(description="The shop team")
    parser.add_argument("--fix", required=True, choices=[BROKEN_DAY])
    options = parser.parse_args()
    FIXED.parent.mkdir(exist_ok=True)
    FIXED.write_text(json.dumps([options.fix]) + "\n", encoding="utf-8",
                     newline="\n")
    print(f"Shop team: amounts of {options.fix} are repaired in the source")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

FILES['store.py'] = r'''"""Everything the project remembers: warehouse.db."""
import sqlite3
from datetime import datetime, timedelta
from decimal import Decimal

DB = "warehouse.db"
FIRST_MARK = "1970-01-01T00:00:00"
OVERLAP = timedelta(minutes=10)
TABLES = """
CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL,
    amount_cents INTEGER NOT NULL, status TEXT NOT NULL,
    updated_at TEXT NOT NULL, deleted INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS quarantine (
    order_id TEXT, updated_at TEXT, reasons TEXT NOT NULL,
    PRIMARY KEY (order_id, updated_at));
CREATE TABLE IF NOT EXISTS runs (
    run_id INTEGER PRIMARY KEY, day TEXT NOT NULL, status TEXT NOT NULL,
    message TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS batches (
    run_id INTEGER PRIMARY KEY, day TEXT NOT NULL, file TEXT NOT NULL,
    sha256 TEXT NOT NULL, status TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS facts (name TEXT PRIMARY KEY, value TEXT NOT NULL);
"""


def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.executescript(TABLES)
    return db


def get_fact(db, name, default=None):
    row = db.execute("SELECT value FROM facts WHERE name = ?",
                     (name,)).fetchone()
    return row["value"] if row else default


def set_fact(db, name, value):
    db.execute("INSERT INTO facts VALUES (?, ?) ON CONFLICT (name) "
               "DO UPDATE SET value = excluded.value", (name, value))


def since(mark):
    """Read again a little before the mark, to catch late commits."""
    return (datetime.fromisoformat(mark) - OVERLAP).isoformat()


def start_run(db, day):
    """One run at a time: a run still marked running here was cut off."""
    with db:
        db.execute("UPDATE runs SET status = 'interrupted' "
                   "WHERE status = 'running'")
        return db.execute("INSERT INTO runs (day, status) "
                          "VALUES (?, 'running')", (day,)).lastrowid


def end_run(db, run_id, status, message=""):
    db.execute("UPDATE runs SET status = ?, message = ? WHERE run_id = ?",
               (status, message, run_id))


def last_batch(db, day):
    return db.execute("SELECT * FROM batches WHERE day = ? "
                      "ORDER BY run_id DESC LIMIT 1", (day,)).fetchone()


def finished_days(db):
    return {row["day"] for row in
            db.execute("SELECT day FROM runs WHERE status = 'success'")}


def known_time(db, order_id):
    row = db.execute("SELECT updated_at FROM orders WHERE order_id = ?",
                     (order_id,)).fetchone()
    return row["updated_at"] if row else None


def comparable(row):
    """The values that source and warehouse must agree on."""
    return {"customer_id": row["customer_id"], "status": row["status"],
            "amount_cents": int(Decimal(row["amount"]) * 100)}


def upsert(db, row):
    values = comparable(row)
    db.execute("INSERT INTO orders VALUES (?, ?, ?, ?, ?, 0) "
               "ON CONFLICT (order_id) DO UPDATE SET "
               "customer_id = excluded.customer_id, "
               "amount_cents = excluded.amount_cents, "
               "status = excluded.status, "
               "updated_at = excluded.updated_at, deleted = 0",
               (row["order_id"], values["customer_id"], values["amount_cents"],
                values["status"], row["updated_at"]))


def put_aside(db, row):
    db.execute("INSERT OR REPLACE INTO quarantine VALUES (?, ?, ?)",
               (row["order_id"], row["updated_at"], row["reasons"]))


def open_quarantine(db):
    """Rejected orders that did not come back later in a good shape."""
    return {row["order_id"] for row in db.execute(
        "SELECT q.order_id FROM quarantine q LEFT JOIN orders o "
        "ON o.order_id = q.order_id AND o.updated_at > q.updated_at "
        "WHERE o.order_id IS NULL")}


def read_orders(db):
    return {row["order_id"]: {"customer_id": row["customer_id"],
                              "status": row["status"],
                              "amount_cents": row["amount_cents"]}
            for row in db.execute("SELECT * FROM orders WHERE deleted = 0")}
'''

FILES['contract.py'] = r'''"""The columns we agreed on with the owner of the source.

    python contract.py rename total amount
"""
import json
import sys
from pathlib import Path

PATH = Path("contract.json")


def read():
    return json.loads(PATH.read_text(encoding="utf-8"))


def translate(row, renamed):
    """Give a renamed column its agreed name again."""
    return {renamed.get(name, name): value for name, value in row.items()}


def main():
    if len(sys.argv) != 4 or sys.argv[1] != "rename":
        print("Usage: python contract.py rename NEW_NAME AGREED_NAME")
        return 2
    new, agreed = sys.argv[2:]
    contract = read()
    if agreed not in contract["columns"]:
        print(f"Not an agreed column: {ascii(agreed)}")
        return 2
    contract["renamed"][new] = agreed
    contract["version"] += 1
    PATH.write_text(json.dumps(contract, indent=2) + "\n", encoding="utf-8",
                    newline="\n")
    print(f"Contract version {contract['version']}: {new} is read as {agreed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

FILES['contract.json'] = r'''{
  "version": 1,
  "columns": ["order_id", "customer_id", "amount", "status", "updated_at"],
  "renamed": {}
}
'''

FILES['reconcile.py'] = r'''"""Compare the shop with the warehouse, order by order.

    python reconcile.py --day 2026-04-06
    python reconcile.py --day 2026-04-06 --repair
"""
import argparse
import json
import sys
from contextlib import closing

import contract
import guard
import store
from pipeline import ask, open_api


def main():
    parser = argparse.ArgumentParser(description="Source against warehouse")
    parser.add_argument("--day", required=True)
    parser.add_argument("--repair", action="store_true")
    options = parser.parse_args()
    renamed = contract.read()["renamed"]
    with open_api() as address:
        rows = [contract.translate(row, renamed) for row in
                ask(address, "/snapshot", day=options.day)["items"]]
    with closing(store.connect()) as db:
        aside = store.open_quarantine(db)
        shop = {row["order_id"]: row for row in rows
                if row["order_id"] not in aside}
        source = {key: store.comparable(row) for key, row in shop.items()}
        target = {key: row for key, row in store.read_orders(db).items()
                  if key not in aside}
        print(f"Source     : {len(source)} orders")
        print(f"Warehouse  : {len(target)} orders")
        print(f"Set aside  : {len(aside)} in quarantine")
        wrong = guard.differences(source, target)
        if wrong is None:
            print("Wrong      : not built yet")
            return 1
        if options.repair:
            with db:
                for key in wrong:
                    if key in shop:
                        store.upsert(db, shop[key])
                    else:
                        db.execute("UPDATE orders SET deleted = 1 "
                                   "WHERE order_id = ?", (key,))
            gone = sum(key not in shop for key in wrong)
            print(f"Repaired   : {len(wrong) - gone} updated, "
                  f"{gone} marked deleted")
            return 0
        with db:
            store.set_fact(db, "reconciled", json.dumps(
                {"day": options.day, "wrong": wrong}))
    print(f"Wrong      : {' '.join(wrong) or 'none'}")
    print(f"Result     : {'MISMATCH' if wrong else 'MATCH'}")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
'''

FILES['status.py'] = r'''"""What the project remembers right now: python status.py"""
from collections import Counter
from contextlib import closing

import store


def main():
    with closing(store.connect()) as db:
        runs = db.execute("SELECT * FROM runs ORDER BY run_id").fetchall()
        orders = len(store.read_orders(db))
        aside = len(store.open_quarantine(db))
        mark = store.get_fact(db, "mark", "none")
    count = Counter(run["status"] for run in runs)
    print(f"Runs       : {len(runs)} (success {count['success']}, "
          f"failed {count['failed']}, "
          f"interrupted {count['interrupted']}, running {count['running']})")
    if runs:
        last = runs[-1]
        print(f"Last run   : {last['run_id']} for {last['day']}, "
              f"{last['status']}")
    print(f"Mark       : {mark}")
    print(f"Orders     : {orders}")
    print(f"Quarantine : {aside} open")


if __name__ == "__main__":
    main()
'''

FILES['health.py'] = r'''"""One answer for the morning: python health.py --now 2026-04-10T06:00:00"""
import argparse
import json
import sys
from contextlib import closing
from datetime import datetime

import guard
import store


def main():
    parser = argparse.ArgumentParser(description="Is the data healthy?")
    parser.add_argument("--now", required=True, type=datetime.fromisoformat)
    options = parser.parse_args()
    with closing(store.connect()) as db:
        last = db.execute("SELECT * FROM runs ORDER BY run_id DESC "
                          "LIMIT 1").fetchone()
        mark = store.get_fact(db, "mark")
        proof = json.loads(store.get_fact(db, "reconciled", "null"))
    if last is None or mark is None:
        print("Health     : NOT HEALTHY, nothing was loaded")
        return 1
    age = options.now - datetime.fromisoformat(mark)
    if proof is None or proof["day"] != last["day"]:
        wrong, text = ["unproven"], f"no reconciliation for {last['day']}"
    else:
        wrong, text = proof["wrong"], " ".join(proof["wrong"]) or "none"
    print(f"Last run   : {last['run_id']} {last['status']}")
    print(f"Data age   : {age.total_seconds() / 3600:.1f} hours")
    print(f"Wrong      : {text}")
    healthy = guard.is_healthy(last["status"], age, wrong)
    if healthy is None:
        print("Health     : not built yet")
        return 1
    print(f"Health     : {'HEALTHY' if healthy else 'NOT HEALTHY'}")
    return 0 if healthy else 1


if __name__ == "__main__":
    sys.exit(main())
'''

FILES['.vscode/settings.json'] = r'''{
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


def write_tree(folder):
    """Write a clean source tree. The folder must not exist yet."""
    folder.mkdir(parents=True)
    for name, text in FILES.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    return folder


def main():
    parser = argparse.ArgumentParser(description="Prepare lecture 39")
    parser.add_argument("--root", default=".",
                        help="folder that holds lecture-39")
    parser.add_argument("--reset", action="store_true",
                        help="delete the project and start again from p01")
    options = parser.parse_args()
    folder = Path(options.root) / FOLDER
    if folder.exists():
        if not options.reset:
            print(f"{FOLDER} exists already. Continue working in it.")
            print("To delete it and start again from p01, add --reset.")
            return 1
        shutil.rmtree(folder)
    write_tree(folder)
    print(f"Wrote a clean source tree: {len(FILES)} files")
    print(f"Ready: cd {FOLDER}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
