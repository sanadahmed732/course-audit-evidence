# Reads one day of orders and counts every order once.
# Screen output is ASCII only.
import csv
import platform
import sys
from datetime import datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ORDERS = PROJECT / "data" / "orders.csv"
LOG = PROJECT / "logs" / "check_orders.txt"

if not ORDERS.exists():
    print("Missing file: data/orders.csv")
    sys.exit(1)

with open(ORDERS, newline="", encoding="utf-8-sig") as file:
    rows = list(csv.DictReader(file))

seen = set()
repeated = []
all_total = 0
correct_total = 0

for row in rows:
    quantity = int(row["Quantity"])
    all_total += quantity
    whole_row = tuple(row.values())
    if whole_row in seen:
        repeated.append(row["Order ID"])
    else:
        seen.add(whole_row)

        correct_total += quantity

lines = [
    f"Rows read      : {len(rows)}",
    f"All rows total : {all_total}",
    f"Repeated rows  : {len(repeated)}  {' '.join(repeated)}".rstrip(),
    f"Correct total  : {correct_total}",
]
for line in lines:
    print(line)

LOG.parent.mkdir(exist_ok=True)
with open(LOG, "a", encoding="ascii") as log:
    log.write(f"Run time       : {datetime.now():%Y-%m-%d %H:%M:%S}\n")
    log.write(f"Python         : {platform.python_version()}\n")
    log.write("\n".join(lines) + "\n\n")
print("Log saved      : logs/check_orders.txt")
