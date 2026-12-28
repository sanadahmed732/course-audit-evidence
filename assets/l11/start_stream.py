# Makes the practice project for lecture eleven. All data is made up (seed 2027).
# data/big_orders.csv has 200000 orders. Screen output is ASCII only.
import random
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "big-day"
LINES = 200_000
PRODUCTS = ["Rice 5 kg", "Tea 250 g", "Sugar 1 kg", "Oil 1 L", "Pasta 400 g"]

ORDERS = """order,product,quantity
1,Rice 5 kg,3
2,Tea 250 g,2
3,Oil 1 L,1
4,Sugar 1 kg,4
5,Pasta 400 g,20
6,Tea 250 g,6
"""

OLD_REPORT = """order,quantity
91,5
92,2
93,7
"""

METER = '''# Loops over read(path). Returns how many items came, and the most memory held at one time.
import tracemalloc


def measure(read, path):
    tracemalloc.start()
    count = 0
    for item in read(path):
        count += 1
    most = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return f"{count} lines, {most / 1_000_000:.1f} MB"
'''

RUN_DAY = '''# Finds the big orders of a very large day. It needs two tools: write them in stream.py.
import csv

from stream import open_report, read_rows

read = 0
big = 0
with open_report("out/big.csv") as file:
    writer = csv.DictWriter(file, fieldnames=["order", "product", "quantity"])
    writer.writeheader()
    for row in read_rows("data/big_orders.csv"):
        read += 1
        if int(row["quantity"]) >= 20:
            writer.writerow(row)
            big += 1
print(f"Read {read}, big {big}")
'''

README = """# Big day

run_day.py is ready. It needs two small tools. Write them in stream.py.

read_rows(path): a generator. It gives the rows of a CSV file, one by one.
- Each row is a dict, from csv.DictReader. The file is UTF-8.
- It never holds the whole file. Three rows asked for, a few lines read.
- The file is closed when the loop ends.

open_report(path): a context manager. It gives a file, open for writing.
- It writes in a file beside the real one: the same path, and .part after it.
- The file is closed at the end, also when the body fails.
- The body worked: the .part file takes the real name, with Path.replace.
- The body failed: the old report stays as it was, and the error comes out.

Both have type hints: path is a str. After the arrow write Iterator[dict] for the
first one, and Iterator[TextIO] for the second. TextIO is an open text file, from typing.
"""


def big_orders():
    """Give the lines of the big file one by one."""
    numbers = random.Random(2027)
    yield "order,product,quantity\n"
    for order in range(1, LINES + 1):
        product = PRODUCTS[int(numbers.random() * len(PRODUCTS))]
        yield f"{order},{product},{1 + int(numbers.random() * 20)}\n"


if PROJECT.exists():
    print("STOPPED: big-day is already here. Nothing was changed.")
    sys.exit(1)

files = {
    "data/orders.csv": ORDERS,
    "out/report.csv": OLD_REPORT,
    "scripts/meter.py": METER,
    "run_day.py": RUN_DAY,
    "README.md": README,
}
for name, text in files.items():
    path = PROJECT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")
with (PROJECT / "data/big_orders.csv").open("w", encoding="ascii", newline="") as file:
    file.writelines(big_orders())

print("Made : big-day")
print(f"Data : made up, {LINES} orders in the big file")