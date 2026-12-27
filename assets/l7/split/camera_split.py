# Splits old-report into a package. Run it from inside old-report.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = Path.cwd()

READING = '''# Reads the orders from the input.
# Screen output is ASCII only.
def read_orders():
    orders = []
    while True:
        text = input()
        if not text:
            return orders
        product, quantity = text.split(",")
        orders.append((product, int(quantity)))
'''

UTILS = '''# The sums and the day name. One module, one job.
# Screen output is ASCII only.
BIG_DAY = 100


def add_up(orders):
    units = {}
    for product, quantity in orders:
        units[product] = units.get(product, 0) + quantity
    return units


def count_units(orders):
    total = 0
    for product, quantity in orders:
        total += quantity
    return total


def find_best(orders):
    best = "none"
    biggest = 0
    for product, number in add_up(orders).items():
        if number > biggest:
            best = product
            biggest = number
    return best

def name_day(total):
    if total > BIG_DAY:
        return "Big day"
    return "Quiet day"
'''

SCREEN = '''# Prints the report.
# Screen output is ASCII only.
def show_day(orders, units, totals, best, day):
    print("Daily report")
    print(f"Orders : {len(orders)}")
    print(f"Units : {units}")
    for product, number in totals.items():
        print(f"{product} : {number}")
    print(f"Best : {best}")
    print(f"Day : {day}")
'''

MAIN = '''from report.reading import read_orders
from report.screen import show_day
from report.utils import add_up, count_units, find_best, name_day

orders = read_orders()
totals = add_up(orders)
units = count_units(orders)
show_day(orders, units, totals, find_best(orders), name_day(units))
'''

if not (PROJECT / "old_report.py").exists() or not (PROJECT / "data" / "orders.txt").exists():
    print("STOPPED: run this inside old-report, beside old_report.py and data")
    sys.exit(1)
if (PROJECT / "report").exists() or (PROJECT / "main.py").exists():
    print("STOPPED: the package is already here. Nothing was changed.")
    sys.exit(1)

report = PROJECT / "report"
report.mkdir()
(report / "__init__.py").write_text("", encoding="ascii", newline="\n")
(report / "reading.py").write_text(READING, encoding="ascii", newline="\n")
(report / "screen.py").write_text(SCREEN, encoding="ascii", newline="\n")
(report / "utils.py").write_text(UTILS, encoding="ascii", newline="\n")
(PROJECT / "main.py").write_text(MAIN, encoding="ascii", newline="\n")
print("Made : report/reading.py")
print("Made : report/screen.py")
print("Made : report/utils.py")
print("Made : main.py")
print("Ready to record")
