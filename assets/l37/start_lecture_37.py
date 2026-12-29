"""Lecture 37 start script. Run OFF CAMERA, before recording or practising.

    python start_lecture_37.py --part 1
    python start_lecture_37.py --part 2

Run it in /c/de-course. Creates the folder lecture-37 inside the current folder (or inside --root).
Existing files are kept. Add --reset to put the files of that part back to
their initial state. Standard library only. Console output is ASCII only.
"""
import argparse
import csv
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

FOLDER = "lecture-37"
COLUMNS = ["order_id", "customer_id", "order_date", "quantity", "unit_price",
           "amount", "status", "updated_at"]

QUALITY = '''"""Quality checks for one daily orders file."""
from collections import Counter
from decimal import Decimal, InvalidOperation

REQUIRED_COLUMNS = ["order_id", "customer_id", "order_date", "quantity",
                    "unit_price", "amount", "status", "updated_at"]
REQUIRED_VALUES = ["order_id", "customer_id", "order_date"]
ACCEPTED_STATUS = {"new", "paid", "shipped", "cancelled"}
MAX_REJECT_RATE = 0.05


def to_int(text):
    """Return a whole number, or None when the text is not one."""
    try:
        return int(text)
    except ValueError:
        return None


def check_schema(header):
    """Return the required columns that the file does not have."""
    missing = []
    # list the required columns the file does not have
    return missing


def check_required(row):
    """Return one problem for every required value that is empty."""
    problems = []
    # report every required value that is empty
    return problems


def check_quantity(row):
    """A quantity must be a whole number above zero."""
    problems = []
    # reject anything that is not a whole number above zero
    return problems


def find_duplicates(rows):
    """Return the order ids that appear more than once in the file."""
    duplicates = set()
    # count every order id, keep the repeated ones
    return duplicates


def check_customer(row, customer_ids):
    """A customer id must exist in the customers list."""
    problems = []
    # is this customer in the customers list?
    return problems


def decide(total, rejected):
    """Return LOAD or STOP for the whole file."""
    decision = "LOAD"
    # stop when the file is empty or too many rows are bad
    return decision


# Ready-made checks. Nothing to type below this line.

def check_status(row):
    if row["status"] not in ACCEPTED_STATUS:
        return ["invalid_status"]
    return []


def check_amount(row):
    """amount must equal quantity * unit_price, compared exactly."""
    quantity = to_int(row.get("quantity", ""))
    if quantity is None:
        return []
    try:
        expected = quantity * Decimal(row["unit_price"])
        if Decimal(row["amount"]) == expected:
            return []
    except InvalidOperation:
        pass
    return ["inconsistent_amount"]
'''

RUN_QUALITY = '''"""Check one orders file: python run_quality.py data/orders_2026-03-01.csv"""
import csv
import sys
from collections import Counter
from pathlib import Path

import quality

OUT = Path("out")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        return reader.fieldnames or [], rows


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, header, lineterminator="\\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    if len(sys.argv) != 2:
        print("Usage: python run_quality.py data/orders_YYYY-MM-DD.csv")
        return 2
    path = Path(sys.argv[1])
    day = path.stem.replace("orders_", "")
    OUT.mkdir(exist_ok=True)
    clean_path = OUT / f"clean_{day}.csv"
    clean_path.unlink(missing_ok=True)  # never leave an old clean file behind

    header, rows = read_csv(path)
    print(f"File: {path.name}")
    missing = quality.check_schema(header)
    if missing:
        print(f"ERROR missing columns: {', '.join(missing)}")
        print("Decision: STOP")
        return 1
    for name in header:
        if name not in quality.REQUIRED_COLUMNS:
            print(f"WARN extra column: {name}")

    _, customers = read_csv(Path("data") / "customers.csv")
    customer_ids = {row["customer_id"] for row in customers}
    duplicates = quality.find_duplicates(rows)
    clean, quarantine, reasons = [], [], Counter()
    for line_number, row in enumerate(rows, start=2):
        problems = (quality.check_required(row) + quality.check_quantity(row)
                    + quality.check_status(row) + quality.check_amount(row)
                    + quality.check_customer(row, customer_ids))
        if row["order_id"] in duplicates:
            problems.append("duplicate_order_id")
        if problems:
            reasons.update(problems)
            quarantine.append({"line_number": line_number,
                               "reasons": ";".join(problems), **row})
        else:
            clean.append(row)

    rate = len(quarantine) / len(rows) if rows else 0
    print(f"Rows read: {len(rows)}")
    print(f"Accepted:  {len(clean)}")
    print(f"Rejected:  {len(quarantine)} ({rate:.1%})")
    for name, count in sorted(reasons.items()):
        print(f"  {name}: {count}")
    write_csv(OUT / f"quarantine_{day}.csv",
              ["line_number", "reasons", *header], quarantine)
    decision = quality.decide(len(rows), len(quarantine))
    if decision == "LOAD":
        write_csv(clean_path, header, clean)
    print(f"Decision: {decision}")
    return 0 if decision == "LOAD" else 1


if __name__ == "__main__":
    sys.exit(main())
'''

RECONCILE = '''"""Compare what the source has with what the warehouse has."""
from datetime import timedelta

MAX_AGE = timedelta(hours=26)  # one daily load plus two hours of grace


def count_gap(source_count, quarantined_count, loaded_count):
    """Rows that are neither loaded nor quarantined. Zero means balanced."""
    gap = None
    # rows that are neither loaded nor quarantined
    return gap


def amount_gap(expected, loaded):
    """Difference between the two control totals, in whole cents."""
    gap = None
    # add up both sides, then subtract
    return gap


def key_differences(expected, loaded):
    """Return (keys only in the source, keys only in the warehouse)."""
    missing = extra = None
    # compare the keys in both directions
    return missing, extra


def value_differences(expected, loaded):
    """Return the keys found on both sides with different values."""
    mismatched = None
    # compare the values of the shared keys
    return mismatched


def late_keys(changed_at, cutoff):
    """Return the keys that changed in the source after the extract."""
    late = set()
    # keep the keys that changed after the extract
    return late


def freshness(newest, now):
    """Return FRESH or STALE for the newest load time."""
    status = "FRESH"
    # is the newest load too old, or missing?
    return status
'''

WAREHOUSE = '''"""Reading and writing helpers for run_reconcile.py and repair_load.py."""
import csv
import sqlite3
from contextlib import closing
from datetime import datetime
from decimal import Decimal

DB = "warehouse.db"
DAY = "2026-03-01"
CUTOFF = datetime.fromisoformat("2026-03-02T01:00:00")  # extract time
DEFAULT_NOW = "2026-03-02T06:00:00"


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def read_source():
    """The source as it is now, re-exported at 06:00."""
    return read_csv(f"data/source_now_{DAY}.csv")


def read_quarantine():
    return read_csv(f"out/quarantine_{DAY}.csv")


def comparable(row):
    """Only the values both sides must agree on. Money in whole cents."""
    return {"customer_id": row["customer_id"], "status": row["status"],
            "amount_cents": int(Decimal(row["amount"]) * 100)}


def read_loaded():
    query = ("SELECT order_id, customer_id, status, amount_cents "
             "FROM orders WHERE order_date = ?")
    with closing(sqlite3.connect(DB)) as db:
        return {key: {"customer_id": customer, "status": status,
                      "amount_cents": cents}
                for key, customer, status, cents in db.execute(query, (DAY,))}


def read_newest_load():
    with closing(sqlite3.connect(DB)) as db:
        value = db.execute("SELECT MAX(loaded_at) FROM orders").fetchone()[0]
    return datetime.fromisoformat(value) if value else None


def prepare(late_keys):
    """Return (source count, late, quarantine count, expected, loaded)."""
    source = read_source()
    changed_at = {row["order_id"]: datetime.fromisoformat(row["updated_at"])
                  for row in source}
    late = late_keys(changed_at, CUTOFF)
    settled = [row for row in source if row["order_id"] not in late]
    quarantine = [row for row in read_quarantine()
                  if row["order_id"] not in late]
    rejected_ids = {row["order_id"] for row in quarantine}
    expected = {row["order_id"]: comparable(row) for row in settled
                if row["order_id"] not in rejected_ids}
    loaded = {key: row for key, row in read_loaded().items()
              if key not in late}
    return len(settled), late, len(quarantine), expected, loaded


def repair(rows, extra, loaded_at):
    """Upsert the given rows and delete the extra keys, all or nothing."""
    upsert = ("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?) "
              "ON CONFLICT (order_id) DO UPDATE SET "
              "customer_id = excluded.customer_id, status = excluded.status, "
              "amount_cents = excluded.amount_cents, "
              "loaded_at = excluded.loaded_at")
    values = [(key, row["customer_id"], DAY, row["status"],
               row["amount_cents"], loaded_at) for key, row in rows.items()]
    with closing(sqlite3.connect(DB)) as db, db:
        db.executemany(upsert, values)
        db.executemany("DELETE FROM orders WHERE order_id = ? "
                       "AND order_date = ?", [(key, DAY) for key in extra])
'''

RUN_RECONCILE = '''"""Compare source and warehouse: python run_reconcile.py [now]"""
import csv
import sys
from datetime import datetime
from pathlib import Path

import reconcile
import warehouse

AUDIT = Path("out") / "audit_log.csv"


def judge(value):
    if value is None:
        return "TODO"
    return "FAIL" if value else "PASS"


def show_keys(keys):
    if keys is None:
        return "not built yet"
    return f"{len(keys)} {' '.join(keys)}".strip()


def main():
    now_text = sys.argv[1] if len(sys.argv) > 1 else warehouse.DEFAULT_NOW
    now = datetime.fromisoformat(now_text)
    source_count, late, rejected, expected, loaded = warehouse.prepare(
        reconcile.late_keys)
    print(f"Late rows set aside: {len(late)}")
    print(f"Source {source_count} | Quarantined {rejected} "
          f"| Loaded {len(loaded)}")

    rows_gap = reconcile.count_gap(source_count, rejected, len(loaded))
    money_gap = reconcile.amount_gap(expected, loaded)
    missing, extra = reconcile.key_differences(expected, loaded)
    mismatched = reconcile.value_differences(expected, loaded)
    age = reconcile.freshness(warehouse.read_newest_load(), now)
    money = "not built yet" if money_gap is None else f"{money_gap / 100:.2f}"
    count = "not built yet" if rows_gap is None else str(rows_gap)
    results = [("count gap", judge(rows_gap), count),
               ("amount gap", judge(money_gap), money),
               ("missing keys", judge(missing), show_keys(missing)),
               ("extra keys", judge(extra), show_keys(extra)),
               ("mismatched", judge(mismatched), show_keys(mismatched)),
               ("freshness", "PASS" if age == "FRESH" else "FAIL", age)]
    for name, status, detail in results:
        print(f"[{status}] {name}: {detail}")

    is_new = not AUDIT.exists()
    with open(AUDIT, "a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\\n")
        if is_new:
            writer.writerow(["checked_at", "day", "check", "status", "detail"])
        for name, status, detail in results:
            writer.writerow([now_text, warehouse.DAY, name, status, detail])
    passed = all(status == "PASS" for _, status, _ in results)
    print(f"Result: {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
'''

REPAIR = '''"""Fix only the keys that reconciliation named: python repair_load.py"""
import sys

import reconcile
import warehouse


def main():
    _, _, _, expected, loaded = warehouse.prepare(reconcile.late_keys)
    missing, extra = reconcile.key_differences(expected, loaded)
    mismatched = reconcile.value_differences(expected, loaded)
    if missing is None or extra is None or mismatched is None:
        print("Finish key_differences and value_differences first.")
        return 2
    rows = {key: expected[key] for key in missing + mismatched}
    warehouse.repair(rows, extra, warehouse.DEFAULT_NOW)
    print(f"Upserted: {len(rows)}")
    print(f"Deleted:  {len(extra)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

# Typing settings for the recording: no pop-up may swallow the Enter key.
SETTINGS = '''{
  "editor.quickSuggestions": {"other": "off", "comments": "off", "strings": "off"},
  "editor.suggestOnTriggerCharacters": false,
  "editor.acceptSuggestionOnEnter": "off",
  "editor.parameterHints.enabled": false,
  "editor.inlineSuggest.enabled": false,
  "editor.formatOnSave": false,
  "files.autoSave": "off"
}
'''

PART_ONE = {"quality.py": QUALITY, "run_quality.py": RUN_QUALITY,
            ".vscode/settings.json": SETTINGS}
PART_TWO = {"reconcile.py": RECONCILE, "warehouse.py": WAREHOUSE,
            "run_reconcile.py": RUN_RECONCILE, "repair_load.py": REPAIR,
            ".vscode/settings.json": SETTINGS}

PRICES = ["45.50", "120.00", "89.75", "15.25", "230.00", "64.99"]
STATUSES = ["paid", "shipped", "new", "paid", "cancelled"]
# Planted faults in orders_2026-03-01.csv: row number -> reason.
BAD_ROWS = {23: "missing_customer_id", 41: "invalid_quantity",
            66: "invalid_quantity", 89: "invalid_status",
            104: "inconsistent_amount", 117: "duplicate_order_id",
            118: "duplicate_order_id", 150: "unknown_customer"}
# Planted faults in warehouse.db.
LOST_ROWS = [17, 102]
CUT_CENTS = [35, 77, 161]
LATE_ROWS = [12, 190]
LEFTOVERS = ["O-0991", "O-0992"]


def good_orders(day):
    """200 valid orders, the same on every run and every machine."""
    start = datetime.fromisoformat(f"{day}T08:00:00")
    rows = []
    for n in range(1, 201):
        quantity, price = n % 5 + 1, PRICES[n % 6]
        rows.append({
            "order_id": f"O-{1000 + n}", "customer_id": f"C-{n * 7 % 40 + 1:03}",
            "order_date": day, "quantity": str(quantity), "unit_price": price,
            "amount": str(quantity * Decimal(price)),
            "status": STATUSES[n % 5],
            "updated_at": (start + timedelta(minutes=4 * n)).isoformat()})
    return rows


def first_day():
    rows = good_orders("2026-03-01")
    for n, row in enumerate(rows, start=1):
        row["coupon_code"] = "SPRING" if n % 25 == 0 else ""
    rows[22]["customer_id"] = ""
    rows[40]["quantity"] = "-3"
    rows[40]["amount"] = str(-3 * Decimal(rows[40]["unit_price"]))
    rows[65]["quantity"] = "two"
    rows[88]["status"] = "payed"
    rows[103]["amount"] = str(Decimal(rows[103]["amount"]) + 100)
    rows[117]["order_id"] = rows[116]["order_id"]
    rows[149]["customer_id"] = "C-999"
    return rows


def write_rows(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, header, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_data_one(folder):
    data = folder / "data"
    write_rows(data / "customers.csv", ["customer_id"],
               [{"customer_id": f"C-{n:03}"} for n in range(1, 41)])
    write_rows(data / "orders_2026-03-01.csv", COLUMNS + ["coupon_code"],
               first_day())
    second = good_orders("2026-03-02")
    for row in second[:30]:
        row["customer_id"] = "C-9" + row["order_id"][-2:]
    write_rows(data / "orders_2026-03-02.csv", COLUMNS, second)
    renamed = ["qty" if name == "quantity" else name for name in COLUMNS]
    third = [{("qty" if k == "quantity" else k): v for k, v in row.items()}
             for row in good_orders("2026-03-03")]
    write_rows(data / "orders_2026-03-03.csv", renamed, third)
    write_rows(data / "orders_2026-03-04.csv", COLUMNS, [])


def write_data_two(folder):
    rows = first_day()
    clean = [r for n, r in enumerate(rows, 1) if n not in BAD_ROWS]
    quarantine = [{"line_number": n + 1, "reasons": BAD_ROWS[n], **r}
                  for n, r in enumerate(rows, 1) if n in BAD_ROWS]
    header = COLUMNS + ["coupon_code"]
    write_rows(folder / "out" / "clean_2026-03-01.csv", header, clean)
    write_rows(folder / "out" / "quarantine_2026-03-01.csv",
               ["line_number", "reasons", *header], quarantine)

    source_now = first_day()
    for n in LATE_ROWS:
        source_now[n - 1]["status"] = "cancelled"
        source_now[n - 1]["updated_at"] = f"2026-03-02T03:{n % 60:02}:00"
    write_rows(folder / "data" / "source_now_2026-03-01.csv", header, source_now)

    lost = {f"O-{1000 + n}" for n in LOST_ROWS}
    cut = {f"O-{1000 + n}" for n in CUT_CENTS}
    loaded = []
    for row in clean:
        if row["order_id"] in lost:
            continue
        cents = int(Decimal(row["amount"]) * 100)
        if row["order_id"] in cut:
            cents = cents // 100 * 100  # the fault: cents were cut off
        loaded.append((row["order_id"], row["customer_id"], row["order_date"],
                       row["status"], cents, "2026-03-02T02:00:00"))
    for key in LEFTOVERS:
        loaded.append((key, "C-001", "2026-03-01", "new", 10000,
                       "2026-03-02T02:00:00"))
    database = folder / "warehouse.db"
    database.unlink(missing_ok=True)
    with closing(sqlite3.connect(database)) as db, db:
        db.execute("CREATE TABLE orders (order_id TEXT PRIMARY KEY, "
                   "customer_id TEXT NOT NULL, order_date TEXT NOT NULL, "
                   "status TEXT NOT NULL, amount_cents INTEGER NOT NULL, "
                   "loaded_at TEXT NOT NULL)")
        db.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)", loaded)
    (folder / "out" / "audit_log.csv").unlink(missing_ok=True)


def prepare_part(folder, part, reset=False, quiet=False):
    """Write the files of one part. Returns the lecture folder."""
    say = (lambda text: None) if quiet else print
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in (PART_ONE if part == 1 else PART_TWO).items():
        path = folder / name
        if path.exists() and not reset:
            say(f"kept  {name}")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        say(f"wrote {name}")
    if part == 1:
        if reset and (folder / "out").exists():
            for old in (folder / "out").glob("*_2026-*.csv"):
                old.unlink()
        write_data_one(folder)
        say("wrote data/ (4 order files and customers.csv)")
    else:
        if reset or not (folder / "warehouse.db").exists():
            write_data_two(folder)
            say("wrote data/, out/ and warehouse.db")
        else:
            say("kept  warehouse.db")
    return folder


def main():
    parser = argparse.ArgumentParser(description="Prepare lecture 37")
    parser.add_argument("--part", type=int, choices=[1, 2], required=True)
    parser.add_argument("--root", default=".", help="folder that holds lecture-37")
    parser.add_argument("--reset", action="store_true",
                        help="overwrite this part with its initial state")
    options = parser.parse_args()
    folder = Path(options.root) / FOLDER
    prepare_part(folder, options.part, options.reset)
    print(f"Ready: cd {FOLDER}")


if __name__ == "__main__":
    main()
