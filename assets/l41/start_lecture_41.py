"""Lecture 41 start script. Run it ONCE, OFF CAMERA, before page p01.

    python start_lecture_41.py

Run it in /c/de-course. Creates the source tree of the lecture in the folder
lecture-41: code only, no data files. Both parts of the lecture work in this
one folder, so it is never run again between them.

Everything runs on this computer against a LOCAL MOCK of an object store. No
cloud account is used, and no cloud behaviour is tested.

Part two needs one library. Install it once, off camera, in the virtual
environment of the course:

    python -m pip install -r lecture-41/requirements.txt

It refuses to touch an existing folder. --reset deletes the whole folder and
starts again from page p01. ASCII output only.
"""
import argparse
import shutil
import sys
from pathlib import Path

FOLDER = "lecture-41"
FILES = {}

FILES['requirements.txt'] = r'''pyarrow==27.0.0
'''

FILES['objects.py'] = r'''"""Part one: six small rules for working with an object store."""
import hashlib


def split_uri(uri):
    """Split s3://bucket/some/key into (bucket, key)."""
    bucket = key = None
    # the first slash after the bucket ends its name
    return bucket, key


def raw_key(source, table, day, name):
    """Build the full key of one raw file."""
    key = None
    # source, table, day, then the file itself
    return key


def put_once(store, bucket, key, data):
    """Create the object, or leave the old one alone. True means created."""
    created = None
    # a raw object is written one time only
    return created


def same_bytes(data, facts):
    """Return True when the stored object is exactly these bytes."""
    same = None
    # compare the fingerprint, not the name and not the size
    return same


def folders(keys, prefix):
    """Return the names that look like folders directly under the prefix."""
    names = None
    # cut the prefix, then keep the part before the next slash
    return names


def move(store, bucket, old, new):
    """There is no rename here: copy, prove the copy, and only then delete."""
    moved = None
    # copy first, then compare both fingerprints
    if moved:
        store.delete(bucket, old)
    return moved
'''

FILES['zones.py'] = r'''"""Part two: six rules that turn a bucket into a data lake."""
import json


def is_allowed(rules, action, key):
    """Everything is refused, unless one rule allows it."""
    allowed = None
    # one rule must match both the action and the start of the key
    return allowed


def ready_days(keys, prefix):
    """Return the days whose last object, _SUCCESS, has arrived."""
    start, end = prefix + "ingest_date=", "/_SUCCESS"
    ready = None
    # the marker is the last thing a day sends
    return ready


def publish(store, bucket, pointer_key, files):
    """Point every reader to the new files, in one single put."""
    # one small object decides what readers see


def undescribed(tables, catalog):
    """Return the tables that exist in the lake and nobody described."""
    unknown = None
    # a table without an owner is the start of a swamp
    return unknown


def expired_keys(items, rule, in_use):
    """Return the old keys under the rule, but never one that is in use."""
    expired = None
    # right place, old enough, and nobody reads it now
    return expired


def monthly_cost(gigabytes, reads, price):
    """Return (storage cost, request cost) for one month."""
    storage = requests = None
    # the space you keep, and the number of times you ask
    return storage, requests
'''

FILES['mock_store.py'] = r'''"""A LOCAL MOCK of an object store. It is not a cloud service.

Everything stays in the folder mock_cloud on this computer: no account, no
password, no network and no bill. It copies a few ideas of real object stores
(buckets, keys, conditional put, versions, delete markers), and nothing here
proves how a real service behaves.
"""
import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path("mock_cloud")
FIRST_DAY = "2026-05-03"
TABLES = """
CREATE TABLE IF NOT EXISTS buckets (name TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS versions (
    number INTEGER PRIMARY KEY, bucket TEXT NOT NULL, key TEXT NOT NULL,
    sha256 TEXT, size INTEGER NOT NULL, created TEXT NOT NULL,
    metadata TEXT NOT NULL, is_delete_marker INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS requests (kind TEXT PRIMARY KEY, count INTEGER);
CREATE TABLE IF NOT EXISTS clock (id INTEGER PRIMARY KEY, today TEXT);
"""
CURRENT = """
SELECT v.* FROM versions v JOIN (SELECT MAX(number) AS number FROM versions
WHERE bucket = ? GROUP BY key) last ON last.number = v.number
WHERE v.is_delete_marker = 0
"""


class NoSuchObject(Exception):
    """There is no current object under this key."""


def connect():
    ROOT.mkdir(exist_ok=True)
    db = sqlite3.connect(ROOT / "index.db")
    db.row_factory = sqlite3.Row
    db.executescript(TABLES)
    return db


def today(db):
    row = db.execute("SELECT today FROM clock").fetchone()
    return row["today"] if row else FIRST_DAY


def count(db, kind):
    db.execute("INSERT INTO requests VALUES (?, 1) ON CONFLICT (kind) "
               "DO UPDATE SET count = count + 1", (kind,))


def current(db, bucket, key):
    row = db.execute("SELECT * FROM versions WHERE bucket = ? AND key = ? "
                     "ORDER BY number DESC LIMIT 1", (bucket, key)).fetchone()
    return None if row is None or row["is_delete_marker"] else row


def make_bucket(bucket):
    with closing(connect()) as db, db:
        db.execute("INSERT OR IGNORE INTO buckets VALUES (?)", (bucket,))


def put(bucket, key, data, only_if_new=False, **metadata):
    """Store a whole object. Returns False when only_if_new finds the key."""
    digest = hashlib.sha256(data).hexdigest()
    with closing(connect()) as db, db:
        if not db.execute("SELECT 1 FROM buckets WHERE name = ?",
                          (bucket,)).fetchone():
            raise NoSuchObject(f"no bucket {bucket}")
        count(db, "PUT")
        if only_if_new and current(db, bucket, key):
            return False
        path = ROOT / "bytes" / digest
        path.parent.mkdir(exist_ok=True)
        if not path.exists():
            path.write_bytes(data)
        db.execute("INSERT INTO versions (bucket, key, sha256, size, created, "
                   "metadata, is_delete_marker) VALUES (?, ?, ?, ?, ?, ?, 0)",
                   (bucket, key, digest, len(data), today(db),
                    json.dumps(metadata)))
    return True


def head(bucket, key):
    """The facts about an object, without its bytes."""
    with closing(connect()) as db, db:
        count(db, "HEAD")
        row = current(db, bucket, key)
    if row is None:
        raise NoSuchObject(key)
    return {**dict(row), "metadata": json.loads(row["metadata"])}


def get(bucket, key):
    with closing(connect()) as db, db:
        count(db, "GET")
        row = current(db, bucket, key)
    if row is None:
        raise NoSuchObject(key)
    return (ROOT / "bytes" / row["sha256"]).read_bytes()


def copy(bucket, old, new):
    facts = head(bucket, old)
    with closing(connect()) as db, db:
        count(db, "COPY")
        db.execute("INSERT INTO versions (bucket, key, sha256, size, created, "
                   "metadata, is_delete_marker) VALUES (?, ?, ?, ?, ?, ?, 0)",
                   (bucket, new, facts["sha256"], facts["size"], today(db),
                    json.dumps(facts["metadata"])))


def delete(bucket, key):
    """Add a delete marker on top. The older versions stay."""
    with closing(connect()) as db, db:
        count(db, "DELETE")
        if current(db, bucket, key):
            db.execute("INSERT INTO versions (bucket, key, size, created, "
                       "metadata, is_delete_marker) VALUES (?, ?, 0, ?, '{}', "
                       "1)", (bucket, key, today(db)))


def undelete(bucket, key):
    """Remove the delete marker, so the version under it is current again."""
    with closing(connect()) as db, db:
        row = db.execute("SELECT * FROM versions WHERE bucket = ? AND key = ? "
                         "ORDER BY number DESC LIMIT 1",
                         (bucket, key)).fetchone()
        if row is None or not row["is_delete_marker"]:
            return False
        db.execute("DELETE FROM versions WHERE number = ?", (row["number"],))
    return True


def objects(bucket, prefix=""):
    """Every current object whose key starts with the prefix, in key order."""
    with closing(connect()) as db, db:
        count(db, "LIST")
        rows = db.execute(CURRENT, (bucket,)).fetchall()
    return sorted((dict(row) for row in rows
                   if row["key"].startswith(prefix)),
                  key=lambda row: row["key"])


def keys(bucket, prefix=""):
    return [item["key"] for item in objects(bucket, prefix)]


def keys_ever_used(bucket):
    """Every key that was ever written, the deleted ones too."""
    with closing(connect()) as db:
        return {row["key"] for row in db.execute(
            "SELECT DISTINCT key FROM versions WHERE bucket = ?", (bucket,))}


def get_today():
    with closing(connect()) as db:
        return today(db)


def set_today(day):
    with closing(connect()) as db, db:
        db.execute("INSERT INTO clock VALUES (1, ?) ON CONFLICT (id) "
                   "DO UPDATE SET today = excluded.today", (day,))


def request_counts():
    with closing(connect()) as db:
        return {row["kind"]: row["count"]
                for row in db.execute("SELECT * FROM requests ORDER BY kind")}
'''

FILES['bucket.py'] = r'''"""Small commands for the local mock store.

    python bucket.py make shop-lake
    python bucket.py ls raw/          (every key that starts with raw/)
    python bucket.py rm KEY           python bucket.py undelete KEY
    python bucket.py empty clean/     python bucket.py date 2026-06-20
"""
import sys
from datetime import date

import mock_store as store

BUCKET = "shop-lake"


def main():
    if len(sys.argv) < 2 or (sys.argv[1] != "ls" and len(sys.argv) != 3):
        print(__doc__.strip())
        return 2
    action, value = sys.argv[1], (sys.argv[2:] or [""])[0]
    if action == "make":
        store.make_bucket(value)
        print(f"Bucket {value} is ready in mock_cloud")
        print("LOCAL MOCK: not a cloud service, no account, no network")
    elif action == "ls":
        found = store.objects(BUCKET, value)
        for item in found:
            print(f"{item['size']:>7}  {item['key']}")
        print(f"{len(found)} object(s)")
    elif action == "rm":
        store.delete(BUCKET, value)
        print(f"Deleted {value}")
    elif action == "undelete":
        if not store.undelete(BUCKET, value):
            print(f"No delete marker on {value}")
            return 1
        print(f"Back again: {value}")
    elif action == "empty":
        found = store.keys(BUCKET, value)
        for key in found:
            store.delete(BUCKET, key)
        print(f"Deleted {len(found)} object(s) under {value}")
    elif action == "date":
        date.fromisoformat(value)
        store.set_today(value)
        print(f"The mock store now believes it is {value}")
    else:
        print(__doc__.strip())
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

FILES['shop.py'] = r'''"""Practice orders and shared helpers. Invented data, no real customers."""
import json
import random
from decimal import Decimal
from pathlib import Path

BUCKET = "shop-lake"
RAW = "raw/shop/orders/"
POINTER = "clean/orders/current.json"
EXPORTS = Path("exports")
CITIES = ["Cairo", "Alexandria", "Tanta", "Zifta"]
PRICES = ["45.50", "120.00", "89.75", "15.25", "230.00", "64.99"]
PER_FILE = 100


class NotBuilt(Exception):
    """A function of the lesson still has no answer in it."""


def orders(day, part, resend=False):
    """The orders of one file. The same input always gives the same output."""
    pick = random.Random(f"{day}/{part}").random
    first = int(day.replace("-", "")) * 1000 + part * PER_FILE
    rows = []
    for n in range(PER_FILE):
        quantity = int(pick() * 4) + 1
        amount = Decimal(PRICES[int(pick() * 6)]) * quantity
        if resend and n < 3:
            amount += 10  # the shop corrected three orders
        rows.append({"order_id": f"O-{first + n}", "order_date": day,
                     "city": CITIES[int(pick() * 4)], "amount": str(amount)})
    return rows


def to_bytes(rows):
    return ("\n".join(json.dumps(row) for row in rows) + "\n").encode("utf-8")


def built(value, name):
    if value is None:
        raise NotBuilt(f"{name}: not built yet")
    return value


def run(main):
    """Run a script, and turn NotBuilt into one short line."""
    try:
        return main() or 0
    except NotBuilt as error:
        print(error)
        return 1
'''

FILES['make_exports.py'] = r'''"""The shop writes its export files on this computer.

    python make_exports.py                       (three days, one file each)
    python make_exports.py --resend 2026-05-02   (same name, corrected data)
"""
import argparse

import shop

DAYS = ["2026-05-01", "2026-05-02", "2026-05-03"]


def main():
    parser = argparse.ArgumentParser(description="Practice exports")
    parser.add_argument("--resend", choices=DAYS)
    options = parser.parse_args()
    shop.EXPORTS.mkdir(exist_ok=True)
    for day in [options.resend] if options.resend else DAYS:
        path = shop.EXPORTS / f"orders_{day}.jsonl"
        path.write_bytes(shop.to_bytes(
            shop.orders(day, 0, resend=bool(options.resend))))
        print(f"{'Sent again' if options.resend else 'Wrote'}: "
              f"{path.as_posix()}")


if __name__ == "__main__":
    main()
'''

FILES['upload.py'] = r'''"""Upload the exports to the raw zone.

    python upload.py s3://shop-lake/
    python upload.py s3://shop-lake/ --new-names   (fingerprint in the name)
"""
import argparse
import hashlib
import sys

import mock_store
import objects
import shop


def main():
    parser = argparse.ArgumentParser(description="Upload to the raw zone")
    parser.add_argument("target")
    parser.add_argument("--new-names", action="store_true")
    options = parser.parse_args()
    bucket, _ = objects.split_uri(options.target)
    print(f"Bucket   : {shop.built(bucket, 'Bucket   ')}")
    created = verified = 0
    files = sorted(shop.EXPORTS.glob("*.jsonl"))
    for path in files:
        data, day = path.read_bytes(), path.stem.replace("orders_", "")
        name = path.name
        if options.new_names:
            name = f"orders_{hashlib.sha256(data).hexdigest()[:8]}.jsonl"
        key = shop.built(objects.raw_key("shop", "orders", day, name),
                         "Key      ")
        done = objects.put_once(mock_store, bucket, key, data)
        if done is None:
            print(f"Would put: {key}")
            continue
        created += done
        same = objects.same_bytes(data, mock_store.head(bucket, key))
        verified += bool(same)
        note = {None: "", True: ", same bytes", False: ", DIFFERENT BYTES"}
        print(f"{'created' if done else 'kept':8} : {key}{note[same]}")
    if done is None:
        raise shop.NotBuilt("Upload   : not built yet")
    print(f"Created  : {created} of {len(files)}")
    if same is None:
        raise shop.NotBuilt("Verified : not built yet")
    print(f"Verified : {verified} of {len(files)}")
    return 0 if verified == len(files) else 1


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['browse.py'] = r'''"""Show the names that look like folders: python browse.py raw/shop/"""
import sys

import mock_store
import objects
import shop


def main():
    prefix = sys.argv[1] if len(sys.argv) > 1 else ""
    keys = mock_store.keys(shop.BUCKET)
    print(f"Real keys: {len(keys)}")
    names = shop.built(objects.folders(keys, prefix), "Folders  ")
    print(f"Folders  : {', '.join(names) or 'none'}")


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['wrong_name.py'] = r'''"""A colleague uploads 40 objects under a misspelled prefix."""
import mock_store
import shop

WRONG = "raw/shop/custmers/"


def main():
    for n in range(40):
        mock_store.put(shop.BUCKET, f"{WRONG}part-{n:02}.json",
                       f'{{"part": {n}}}\n'.encode("utf-8"))
    print(f"Uploaded 40 objects to {WRONG}")


if __name__ == "__main__":
    main()
'''

FILES['rename.py'] = r'''"""Give a prefix a new name: python rename.py OLD_PREFIX NEW_PREFIX"""
import sys

import mock_store
import objects
import shop


def main():
    if len(sys.argv) != 3:
        print("Usage: python rename.py OLD_PREFIX NEW_PREFIX")
        return 2
    old, new = sys.argv[1:]
    before = mock_store.request_counts()
    keys, moved = mock_store.keys(shop.BUCKET, old), 0
    for key in keys:
        moved += shop.built(objects.move(mock_store, shop.BUCKET, key,
                                         new + key.removeprefix(old)), "Move")
    after = mock_store.request_counts()
    print(f"Moved    : {moved} of {len(keys)}")
    for kind in ("COPY", "DELETE"):
        print(f"{kind:8} : {after.get(kind, 0) - before.get(kind, 0)} "
              "requests")
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['access.py'] = r'''"""Who may do what? python access.py

These rules are checked by our own code. In a real cloud the service itself
must check them.
"""
import sys

import shop
import zones

RULES = {
    "loader": [{"actions": ["put"], "prefix": "raw/"}],
    "cleaner": [{"actions": ["get"], "prefix": "raw/"},
                {"actions": ["get", "put"], "prefix": "clean/"}],
    "analyst": [{"actions": ["get"], "prefix": "clean/"}]}
TRIES = [("loader", "put", "raw/shop/orders/a.jsonl"),
         ("cleaner", "get", "raw/shop/orders/a.jsonl"),
         ("cleaner", "put", "raw/shop/orders/a.jsonl"),
         ("analyst", "get", "clean/orders/current.json"),
         ("analyst", "get", "raw/shop/orders/a.jsonl"),
         ("analyst", "delete", "clean/orders/current.json"),
         ("visitor", "get", "clean/orders/current.json")]


def main():
    for who, action, key in TRIES:
        allowed = shop.built(
            zones.is_allowed(RULES.get(who, []), action, key), "Access")
        print(f"{'ALLOWED' if allowed else 'refused':8} {who:8} "
              f"{action:7} {key}")


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['arrive.py'] = r'''"""Orders arrive in the raw zone, two files and a marker for every day.

    python arrive.py 2026-05-04 --half   (one file, the rest is on its way)
    python arrive.py 2026-05-04          (everything, and the marker last)
"""
import argparse

import mock_store
import shop


def main():
    parser = argparse.ArgumentParser(description="Practice arrivals")
    parser.add_argument("days", nargs="+")
    parser.add_argument("--half", action="store_true")
    options = parser.parse_args()
    for day in options.days:
        folder = f"{shop.RAW}ingest_date={day}/"
        for part in (1,) if options.half else (1, 2):
            mock_store.put(shop.BUCKET, f"{folder}part-{part}.jsonl",
                           shop.to_bytes(shop.orders(day, part)),
                           only_if_new=True)
        if not options.half:
            mock_store.put(shop.BUCKET, folder + "_SUCCESS", b"",
                           only_if_new=True)
        print(f"{day}: {'one file, no marker yet' if options.half else 'complete'}")


if __name__ == "__main__":
    main()
'''

FILES['clean.py'] = r'''"""Build the clean orders from every complete day: python clean.py"""
import io
import json
import re
import sys

import pyarrow as pa
import pyarrow.parquet as pq

import mock_store
import shop
import zones


def main():
    keys = mock_store.keys(shop.BUCKET, shop.RAW)
    days = shop.built(zones.ready_days(keys, shop.RAW), "Ready days")
    print(f"Ready days  : {' '.join(day[5:] for day in days) or 'none'}")
    items = [item for item in mock_store.objects(shop.BUCKET, shop.RAW)
             if item["key"].endswith(".jsonl")
             and re.search(r"ingest_date=([^/]+)/", item["key"])[1] in days]
    latest = {}  # the newest upload of an order wins
    for item in sorted(items, key=lambda item: item["number"]):
        data = mock_store.get(shop.BUCKET, item["key"])
        for line in data.decode("utf-8").splitlines():
            row = json.loads(line)
            latest[row["order_id"]] = row
    if not latest:
        print("Nothing to build")
        return 1
    # A deleted version keeps its number, so no number is used twice.
    used = [int(number) for key in mock_store.keys_ever_used(shop.BUCKET)
            for number in re.findall(r"^clean/orders/version=(\d+)/", key)]
    version = max(used, default=0) + 1
    buffer = io.BytesIO()
    pq.write_table(pa.Table.from_pylist(
        [latest[key] for key in sorted(latest)]), buffer)
    key = f"clean/orders/version={version:03}/orders.parquet"
    mock_store.put(shop.BUCKET, key, buffer.getvalue(), only_if_new=True)
    print(f"Wrote       : {key}, {len(latest)} orders")
    zones.publish(mock_store, shop.BUCKET, shop.POINTER, [key])
    try:
        seen = json.loads(mock_store.get(shop.BUCKET, shop.POINTER))["files"]
    except mock_store.NoSuchObject:
        raise shop.NotBuilt("Published   : not built yet") from None
    print(f"Readers see : {', '.join(seen)}")
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['report.py'] = r'''"""Sales by city, from whatever is published now: python report.py"""
import io
import json
import sys
from collections import defaultdict
from decimal import Decimal

import pyarrow.parquet as pq

import mock_store
import shop


def main():
    try:
        files = json.loads(mock_store.get(shop.BUCKET, shop.POINTER))["files"]
    except mock_store.NoSuchObject:
        print("Nothing is published")
        return 1
    totals, count = defaultdict(Decimal), 0
    for key in files:
        table = pq.read_table(io.BytesIO(mock_store.get(shop.BUCKET, key)))
        for row in table.to_pylist():
            totals[row["city"]] += Decimal(row["amount"])
            count += 1
    for city, amount in sorted(totals.items()):
        print(f"{city:10} {amount:>10}")
    print(f"{'Total':10} {sum(totals.values()):>10} from {count} orders")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

FILES['catalog.py'] = r'''"""The list of tables, with an owner for each one.

    python catalog.py
    python catalog.py describe raw/shop/orders sales-team
"""
import json
import sys

import mock_store
import shop
import zones

KEY = "catalog/tables.json"


def tables():
    """raw has a source level: raw/source/table. clean does not."""
    found = set()
    for key in mock_store.keys(shop.BUCKET):
        parts = key.split("/")
        depth = {"raw": 3, "clean": 2}.get(parts[0], 0)
        if depth and len(parts) > depth:
            found.add("/".join(parts[:depth]))
    return found


def main():
    try:
        catalog = json.loads(mock_store.get(shop.BUCKET, KEY))
    except mock_store.NoSuchObject:
        catalog = {}
    if len(sys.argv) == 4 and sys.argv[1] == "describe":
        name, owner = sys.argv[2:]
        if name not in tables():
            print(f"No such table: {ascii(name)}")
            return 1
        catalog[name] = {"owner": owner}
        mock_store.put(shop.BUCKET, KEY,
                       json.dumps(catalog, indent=1).encode("utf-8"))
        print(f"Described {name}, owner: {owner}")
        return 0
    if len(sys.argv) != 1:
        print(__doc__.strip())
        return 2
    print(f"Tables     : {len(tables())}")
    unknown = shop.built(zones.undescribed(tables(), catalog), "Undescribed")
    print(f"Undescribed: {', '.join(unknown) or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['lifecycle.py'] = r'''"""Delete old copies of the clean orders.

    python lifecycle.py            (only show)
    python lifecycle.py --apply    (delete)
"""
import json
import sys
from datetime import date

import mock_store
import shop
import zones

RULE = {"prefix": "clean/orders/version=", "days": 30}


def main():
    today = date.fromisoformat(mock_store.get_today())
    items = [{"key": item["key"], "age_days":
              (today - date.fromisoformat(item["created"])).days}
             for item in mock_store.objects(shop.BUCKET)]
    in_use = json.loads(mock_store.get(shop.BUCKET, shop.POINTER))["files"]
    print(f"Today      : {today}")
    print(f"Rule       : {RULE['prefix']} older than {RULE['days']} days")
    print(f"In use     : {', '.join(in_use)}")
    expired = shop.built(zones.expired_keys(items, RULE, in_use),
                         "Expired    ")
    for key in expired:
        print(f"Expired    : {key}")
        if "--apply" in sys.argv:
            mock_store.delete(shop.BUCKET, key)
    print(f"{'Deleted' if '--apply' in sys.argv else 'To delete'}: "
          f"{len(expired)}")


if __name__ == "__main__":
    sys.exit(shop.run(main))
'''

FILES['cost.py'] = r'''"""One month of cost for the same data in two shapes: python cost.py

The prices are invented for practice. They are not the prices of any service.
"""
import sys

import shop
import zones

PRICE = {"gb_month": 0.02, "per_1000_reads": 0.0005}
GIGABYTES, READERS = 100, 1000   # 1000 full reads in a month


def main():
    print("PRACTICE PRICES, not a real bill")
    for name, files in (("1,000,000 small files", 1_000_000),
                        ("400 large files", 400)):
        storage, requests = zones.monthly_cost(GIGABYTES, files * READERS,
                                               PRICE)
        shop.built(storage, "Cost")
        print(f"{name:22}: storage {storage:6.2f}, requests {requests:7.2f}")


if __name__ == "__main__":
    sys.exit(shop.run(main))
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
    parser = argparse.ArgumentParser(description="Prepare lecture 41")
    parser.add_argument("--root", default=".",
                        help="folder that holds lecture-41")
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
