# Makes the practice project for lecture nine. All data is made up.
# The token in it is fake on purpose. Screen output is ASCII only.
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "order-loader"

ORDERS = """order,product,quantity
1,Rice 5 kg,3
2,Tea 250 g,two
3,Oil 1 L,0
4,Sugar 1 kg,4
5,Pasta 400 g,500
"""

UNITS = '''import csv
from pathlib import Path
def read_rows():
    with Path("data/orders.csv").open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))
def get_quantity(row):
    return int(row["quantity"])
def add_up(rows):
    total = 0
    for row in rows:
        total += get_quantity(row)
    return total
print("Units :", add_up(read_rows()))
'''

CONFIG = """# Settings of the order loader
orders_file = "data/orders.csv"
log_file = "loader.log"
max_quantity = 100
"""

LOADER = '''# Loads the orders of one day. It dies on the first bad order.
import csv
import json
from pathlib import Path

TOKEN = "fake-token-not-real"  # for the shop service

with Path("data/orders.csv").open(encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))
for row in rows:
    row["quantity"] = int(row["quantity"])

Path("out").mkdir(exist_ok=True)
with Path("out/loaded.jsonl").open("w", encoding="utf-8", newline="") as file:
    for row in rows:
        file.write(json.dumps(row) + "\\n")
print("Loaded :", len(rows))
'''

README = """# Order loader

load_orders.py dies on the first bad order. Make it finish the day.

- Settings come from config.toml: orders_file, log_file, max_quantity.
- The token comes from the environment: SHOP_TOKEN. Never print it or log it.

What can go wrong:
- No SHOP_TOKEN: stop with one clear line and exit code 1.
- No orders file: log an ERROR, then stop the same way.
- A quantity that is not a whole number from 1 to max_quantity:
  log a WARNING with the order number, skip the order, go on.
- Anything else: do not hide it. Let it through.

Good orders go to out/loaded.jsonl, one json.dumps(row) on each line.
Each log line has the time, the level and the message. The last one ends with:
INFO Loaded 2, skipped 3
"""

STAGED = {
    'dates.py': 'from datetime import datetime\ndef read_day(text):\n    return datetime.strptime(text, "%d/%m/%Y")\nprint(read_day("45/12/2026"))',
    'try_it.py': 'for text in ["3", "two", "4"]:\n\n        print(int(text))\n\n        print("Not a number :", text)',
    'open_day.py': 'from pathlib import Path\ntry:\n    text = Path("data/orders.cvs").read_text(encoding="utf-8")\n\n\n\n    print("Lines :", len(text.splitlines()))\n\n',
    'quantity.py': 'def read_quantity(text):\n    quantity = int(text)\n\n\n    return quantity\nprint(read_quantity("3"))\n',
    'safe.py': 'import csv\nfrom pathlib import Path\ndef read_rows():\n    with Path("data/orders.csv").open(encoding="utf-8", newline="") as file:\n        return list(csv.DictReader(file))\ndef get_quantity(row):\n    quantity = int(row["quantity"])\n    if quantity < 1:\n        raise ValueError(f"quantity must be 1 or more, not {quantity}")\n    return quantity\ndef add_up(rows):\n    total = 0\n    for row in rows:\n\n\n\n\n    return total\nprint("Units :", add_up(read_rows()))',
    'total.py': 'quantities = [3, 4, 2]\ntotal = 0\nfor quantity in quantities:\n\nprint("Total :", total)',
    'prices.py': 'def read_price(text):\n    price = float(text)\n    if price <= 0:\n        raise ValueError(f"price must be more than 0, not {price}")\n    return price\ndef add_prices(texts):\n    total = 0\n    skipped = 0\n    for text in texts:\n        try:\n            total += read_price(text)\n\n            skipped += 1\n    return total, skipped',
}

if PROJECT.exists():
    print("STOPPED: order-loader is already here. Nothing was changed.")
    sys.exit(1)

files = {
    "data/orders.csv": ORDERS,
    "scripts/units.py": UNITS,
    "config.toml": CONFIG,
    "load_orders.py": LOADER,
    "README.md": README,
}
for name, text in files.items():
    path = PROJECT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")

for _name, _text in STAGED.items():
    _path = PROJECT / "scripts" / _name
    _path.parent.mkdir(parents=True, exist_ok=True)
    _path.write_text(_text, encoding="ascii", newline="\n")

print("Made : order-loader")
print("Data : made up, and the token is fake")