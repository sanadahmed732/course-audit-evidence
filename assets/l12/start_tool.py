# Makes the two practice projects for lecture twelve. All data is made up.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

ORDERS = """order,product,quantity
1,Rice 5 kg,3
2,Tea 250 g,2
3,Oil 1 L,1
4,Sugar 1 kg,4
5,Tea 250 g,6
6,Rice 5 kg,2
7,Pasta 400 g,3
"""

REPORT = '''import csv
from pathlib import Path

from prettytable import PrettyTable


def make_table(path, top):
    """Add up the units of each product, and return a table of the biggest ones."""
    units = {}
    with Path(path).open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            units[row["product"]] = units.get(row["product"], 0) + int(row["quantity"])
    table = PrettyTable(["product", "units"])
    for product in sorted(units, key=units.get, reverse=True)[:top]:
        table.add_row([product, units[product]])

    return table


print(make_table("data/orders.csv", 3))
'''

STOCK = """product,units
Rice 5 kg,40
Tea 250 g,4
Oil 1 L,9
Sugar 1 kg,25
Pasta 400 g,2
"""

ALERT = '''import csv
from pathlib import Path

from prettytable import PrettyTable


def low_table(path, below):
    """Return a table of the products that have fewer units than below."""
    table = PrettyTable(["product", "units"])
    with Path(path).open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            if int(row["units"]) < below:
                table.add_row([row["product"], row["units"]])
    return table


print(low_table("data/stock.csv", 10))
'''


NEEDS = "prettytable>=3.0,<4\n"

IGNORE = """.venv/
fresh/
*.egg-info/
__pycache__/
"""

TASK = """# Stock alert: the task

Part one
- Make a virtual environment in this folder. Its name is .venv
- Install what needs.txt asks for. That is a range.
- Write every installed package, with its exact version, in requirements.txt
- python stock_alert.py shows a table.

Part two: turn stock_alert.py into a command
- The code goes in src/stock_alert.
- pyproject.toml has the name stock-alert, requires-python, the dependency, and the command.
- stock-alert data/stock.csv --below 5 shows the products with fewer than 5 units.
- --below is a whole number. Without it, 10 is used.
- A file that is not there: one clear line, exit code 1, no traceback.
- README.md has every command, from an empty environment to a table, in bash blocks.
  A stranger copies them one by one from inside this folder, and it works.
"""

projects = {
    "shop-report/data/orders.csv": ORDERS,
    "shop-report/report.py": REPORT,
    "shop-report/.gitignore": IGNORE,
    "stock-alert/data/stock.csv": STOCK,

    "stock-alert/stock_alert.py": ALERT,
    "stock-alert/needs.txt": NEEDS,
    "stock-alert/.gitignore": IGNORE,
    "stock-alert/TASK.md": TASK,
}

for name in ("shop-report", "stock-alert"):
    if (HERE / name).exists():
        print(f"STOPPED: {name} is already here. Nothing was changed.")
        sys.exit(1)

for name, text in projects.items():
    path = HERE / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")

print("Made : shop-report, stock-alert")
print("Data : made up")