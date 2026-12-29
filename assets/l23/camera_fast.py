# FOR THE RECORDING ONLY. Do not give this file to learners.
# Measures, makes the indexes and writes claims.csv in shop-fast, with one mistake that is there on purpose.
#   python ../camera_fast.py 1   for cue 21
#   python ../camera_fast.py 2   for cue 23-P17
# It works in the database shop, so type source ../../17/shop-db/pg.env first. shop has to be big: psql -f big.sql.
# The times in claims.csv are measured on this machine, so they are different each time.
# Screen output is ASCII only.
import re
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-fast"

INDEXES = {
    "1": """CREATE INDEX lines_order_id ON sales.lines (order_id);
CREATE INDEX payments_paid_on ON sales.payments (paid_on);
""",
    "2": """CREATE INDEX lines_order_id ON sales.lines (order_id);
CREATE INDEX payments_paid_on ON sales.payments (paid_on);
CREATE INDEX orders_biggest ON sales.orders (amount DESC, order_id);
CREATE INDEX orders_customer_id ON sales.orders (customer_id);
CREATE INDEX payments_order_id ON sales.payments (order_id);
""",
}
MONTH = """EXPLAIN ANALYZE
SELECT payment_id, amount
FROM sales.payments
WHERE paid_on BETWEEN '2026-11-01' AND '2026-12-01';
"""
NAMES = {"1": ("order", "week"), "2": ("month", "top", "paid")}


def run(*words):
    done = subprocess.run(words, cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode or "ERROR" in done.stderr:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)
    return done.stdout


def write(name, text):
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")


if len(sys.argv) != 2 or sys.argv[1] not in INDEXES:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-fast here.")
    sys.exit(1)
part = sys.argv[1]
run("psql", "-f", "clean.sql")
if part == "2":
    run("psql", "-f", "indexes.sql")
for name in NAMES[part]:
    write(f"before/{name}.txt", run("psql", "-f", f"{name}.sql"))
if part == "2":
    write("month.sql", MONTH)
    run("psql", "-f", "clean.sql")
write("indexes.sql", INDEXES[part])
run("psql", "-f", "indexes.sql")
claims = (PROJECT / "claims.csv").read_text(encoding="ascii").rstrip("\n") + "\n"
for name in NAMES[part]:
    run("psql", "-f", f"{name}.sql")
    write(f"after/{name}.txt", run("psql", "-f", f"{name}.sql"))
    times = []
    for folder in ("before", "after"):
        text = (PROJECT / folder / f"{name}.txt").read_text(encoding="ascii")
        times.append(re.search(r"Execution Time: ([0-9.]+)", text)[1])
        rows = re.search(r"rows=(\d+)\.?\d* loops", text)[1]
    if name == "order":
        times = ["100", "1"]
    claims += ",".join([name, rows, *times]) + "\n"
write("claims.csv", claims)
if part == "2":
    run("git", "add", ".")
    run("git", "commit", "-m", "Answer part two")
print("Ready to record")
