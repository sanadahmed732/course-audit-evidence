# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts a split version with two mistakes in old-report, for cues 7-P25 and 7-P26.
# Screen output is ASCII only.
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "old-report"
FILES = {
    "main.py": '''from report.reading import read_orders
from report.screen import show_report
from report.utils import add_up, count_units, find_best, name_day

orders = read_orders()
units = count_units(orders)
total = add_up(units)
show_report(orders, units, total, find_best(units), name_day(total))
''',
    "report/__init__.py": "",
    "report/reading.py": '''def read_orders():
    """Read orders until an empty line. Return a list of (product, quantity)."""
    orders = []
    while True:
        text = input()
        if not text:
            return orders
        product, quantity = text.split(",")
        orders.append((product, int(quantity)))
''',
    "report/screen.py": '''def show_report(orders, units, total, best, day):
    print("Daily report")
    print(f"Orders : {len(orders)}")
    print(f"Units : {total}")
    for product, number in units.items():
        print(f"{product} : {number}")
    print(f"Best : {best}")
    print(f"Day : {day}")
''',
    "report/utils.py": '''BIG_DAY = 100


def count_units(orders):
    """Return a dict: product, then its units."""
    units = {}
    for product, quantity in orders:
        units[product] = units.get(product, 0) + quantity
    return units


def add_up(units):
    total = 0
    for product, number in units.items():
        total += number
    return total


def find_best(units):
    best = "none"
    biggest = 0
    for product, number in units.items():
        if number > biggest:
            best = product
            biggest = number
    return best


def name_day(total):
    if total > BIG_DAY:
        return "Big day"
    return "Quiet day"
''',
}

if not (PROJECT / "old_report.py").exists():
    print("STOPPED: old-report is not here. Run start_report.py first.")
    sys.exit(1)
if (PROJECT / "report").exists() or (PROJECT / "main.py").exists():
    print("STOPPED: old-report already has a split version. Nothing was changed.")
    sys.exit(1)

(PROJECT / "report").mkdir()
for name, text in FILES.items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
print("Ready to record")