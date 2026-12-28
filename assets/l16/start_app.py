# Makes the project of lecture sixteen: the data, the settings, the task,
# and a folder named parts, with the pieces that the lectures before built.
# All data is made up. Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

NEEDS = "pandas>=3.1,<4\npytest>=9,<10\n"

IGNORE = """.venv/
*.egg-info/
__pycache__/
.pytest_cache/
.env
out/
*.log
"""

CONFIG = """cities_file = "data/cities.csv"
report_file = "out/report.csv"
log_file = "day.log"
max_quantity = 100
"""

ORDERS_CSV = """order,city,product,quantity,price
1001,Tanta,Rice 5 kg,3,210.50
1002,Zifta,Tea 250 g,2,45.50
1003,Cairo,Oil 1 L,4,80
1004,Tanta,TV 43 inch,1,"12,500"
1005,Cairo,Sugar 1 kg,0,32
1006,Mansoura,Tea 250 g,6,45.50
1007,Zifta,Rice 5 kg,2,-
1008,Cairo,Pasta 400 g,10,18
1009,Tanta,Oil 1 L,2,80
"""

CITIES_CSV = """city,region
Tanta,Delta
Zifta,Delta
Cairo,Capital
Aswan,South
"""

CARD = """[build-system]
requires = ["setuptools>=77"]
build-backend = "setuptools.build_meta"

[project]
name = "day-report"
version = "0.1.0"
requires-python = ">=3.14"
dependencies = ["pandas>=3.1,<4"]

[project.scripts]
day-report = "day_report.cli:main"
"""

SETTINGS = '''import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    cities_file: str
    report_file: str
    log_file: str
    max_quantity: int


def read_settings(path):
    """Read the settings file, such as config.toml."""
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    return Settings(data["cities_file"], data["report_file"], data["log_file"], data["max_quantity"])
'''

ORDERS = '''import csv
import logging
from pathlib import Path


def read_quantity(text, limit):
    quantity = int(text)
    if quantity < 1 or quantity > limit:
        raise ValueError(f"quantity must be 1 to {limit}, not {quantity}")
    return quantity


def read_price(text):
    price = float(text.replace(",", ""))
    if price <= 0:
        raise ValueError(f"price must be more than 0, not {price}")
    return price


class Orders:
    """One orders file. It gives the good orders, and counts the bad ones."""

    def __init__(self, path, max_quantity):
        self.path = path
        self.max_quantity = max_quantity
        self.kept = 0
        self.rejected = 0

    def read(self):
        with Path(self.path).open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                try:
                    amount = read_quantity(row["quantity"], self.max_quantity) * read_price(row["price"])
                except ValueError as error:
                    self.rejected += 1
                    logging.warning(f"Order {row['order']} rejected: {error}")
                else:
                    self.kept += 1
                    yield {"order": row["order"], "city": row["city"], "amount": amount}
'''

BATCHES = '''def in_batches(items, size):
    """Give the items in lists of this size. The last list may be shorter."""
    batch = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch
'''

SAVE = '''from pathlib import Path


def save_report(table, path):
    """Write beside the report first, then swap. A crash never leaves half a report."""
    path = Path(path)
    path.parent.mkdir(exist_ok=True)
    part = path.with_suffix(".part")
    table.to_csv(part, index=False)
    part.replace(path)
'''

CLI = '''import argparse


def main():
    parser = argparse.ArgumentParser(prog="day-report", description="Report the orders of one day by region")
    parser.add_argument("path", help="the orders file, CSV")
    args = parser.parse_args()
    print("Orders file :", args.path)
'''

MEASURE = '''# Counts a made-up day, then a day twice as long, and shows the most memory each one needed.
# Run it from inside day-report: python measure.py. Screen output is ASCII only.
import random
import tracemalloc

import pandas as pd

from day_report.report import by_region

CITIES = ["Tanta", "Zifta", "Cairo", "Mansoura"]


def made_up(count):
    numbers = random.Random(16)
    for order in range(count):
        yield {"order": str(order), "city": numbers.choice(CITIES), "amount": numbers.randint(20, 500)}


cities = pd.read_csv("data/cities.csv")
by_region(made_up(100), cities)
for count in (100_000, 200_000):
    tracemalloc.start()
    report = by_region(made_up(count), cities)
    memory = tracemalloc.get_traced_memory()[1] / 1_000_000
    tracemalloc.stop()
    print(f"Orders : {report['orders'].sum()}  Memory : {memory:.0f} MB  Total : {report['total'].sum()}")
'''

TASK = """# Day report: the task

One small tool, day-report. It reads the orders of one day, leaves the bad ones out,
and reports the good ones by region. You build it in the video, then you finish it alone.

Part one: finish the command, in src/day_report/cli.py
- --config NAME reads another settings file. Without it, the tool reads config.toml.
- When a file is not there, the tool prints one line, No file: NAME, and stops with exit code 1.
- The last line of the log says how it ended, like INFO Kept 7, rejected 2.
- The screen still ends with the two lines Kept and Rejected.

Part two: finish the project, so that a stranger can use it
- --region NAME reports one region only, on the screen and in the report file.
  For a region that is not in the report, the tool prints Unknown region: NAME, and stops
  with exit code 1. The report file from before stays as it was.
- pick_region(table, name) in report.py does that work. It raises ValueError for an unknown region.
- tests/test_report.py tests by_region with numbers you worked out by hand, and one city with no region.
  It also tests pick_region, with a region that is there and with one that is not.
- README.md has one code block with every command: make the environment, install, run, test.
- README.md has a heading, ## Parts. Under it, one line for each file in src/day_report,
  with the number of the lecture it came from. Leave __init__.py out.
- README.md has a heading, ## If the data doubled. Under it, name the file you would change first, and why.
- Everything is committed in Git, on the branch main.
"""

project = {
    "needs.txt": NEEDS,
    ".gitignore": IGNORE,
    "config.toml": CONFIG,
    "TASK.md": TASK,
    "measure.py": MEASURE,
    "data/orders.csv": ORDERS_CSV,
    "data/cities.csv": CITIES_CSV,
    "parts/pyproject.toml": CARD,
    "parts/__init__.py": "",
    "parts/settings.py": SETTINGS,
    "parts/orders.py": ORDERS,
    "parts/batches.py": BATCHES,
    "parts/save.py": SAVE,
    "parts/cli.py": CLI,
}

if (HERE / "day-report").exists():
    print("STOPPED: day-report is already here. Nothing was changed.")
    sys.exit(1)

for name, text in project.items():
    path = HERE / "day-report" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")

print("Made : day-report")
print("Data : made up")