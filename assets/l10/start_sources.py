# Makes the practice project for lecture ten. All data is made up.
# There is no token in it. Screen output is ASCII only.
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-day"

ORDERS = """order,product,quantity
1,Rice 5 kg,3
2,Tea 250 g,2
3,Oil 1 L,1
4,Sugar 1 kg,4
5,Pasta 400 g,500
"""

RETURNS = """order;product;quantity
1;Rice 5 kg;1
4;Sugar 1 kg;2
"""

WEB = """{"order": "W1", "product": "Tea 250 g", "quantity": 6}
{"order": "W2", "product": "Oil 1 L", "quantity": 2}
{"order": "W3", "product": "Rice 5 kg", "quantity": 1}
"""

LOOSE = '''import csv
from pathlib import Path
orders_path = "data/orders.csv"
orders_separator = ","
returns_path = "data/returns.csv"
returns_separator = ";"
def read_rows(path, separator):
    with Path(path).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, delimiter=separator))
print(read_rows(orders_path, orders_separator)[0])
print(read_rows(returns_path, orders_separator)[0])
'''

CONFIG = """# Settings of the day
name = "shop day"
max_quantity = 100

[[sources]]
name = "orders"
path = "data/orders.csv"
separator = ","

[[sources]]
name = "returns"
path = "data/returns.csv"
separator = ";"
"""

RUN_DAY = '''# Reads one day from every source. It needs two classes: write them in pipeline.py.
import os
import sys
import tomllib
from pathlib import Path

from pipeline import PipelineConfig, Source

token = os.environ.get("SHOP_TOKEN")
if not token:
    sys.exit("SHOP_TOKEN is not set")

settings = tomllib.loads(Path("config.toml").read_text(encoding="utf-8"))
sources = []
for item in settings["sources"]:
    sources.append(Source(item["name"], item["path"], item["separator"]))
config = PipelineConfig(settings["name"], sources, token, settings["max_quantity"])

print(config)
for source in config.sources:
    rows = source.read()
    good = [row for row in rows if 1 <= int(row["quantity"]) <= config.max_quantity]
    print(f"{source.name} : {len(rows)} rows, {len(good)} good")
'''

README = """# Shop day

run_day.py is ready. It needs two small classes. Write them in pipeline.py.

Source(name, path, separator): one file to read.
- separator is a comma when nobody gives one.
- read() returns the rows of that file, a list of dicts, from csv.DictReader.

PipelineConfig(name, sources, token, max_quantity): the settings of one run.
- sources is a list of Source objects. The config has them. It is not one of them.
- max_quantity is 100 when nobody gives one. Below 1: raise ValueError.
- After it is made, no field can be changed.
- Two configs with the same values are equal.
- print(config) shows the settings, and never the token.

The token comes from the environment: SHOP_TOKEN. run_day.py reads it for you.
"""

if PROJECT.exists():
    print("STOPPED: shop-day is already here. Nothing was changed.")
    sys.exit(1)

files = {
    "data/orders.csv": ORDERS,
    "data/returns.csv": RETURNS,
    "data/web.jsonl": WEB,
    "scripts/loose.py": LOOSE,
    "config.toml": CONFIG,
    "run_day.py": RUN_DAY,
    "README.md": README,
}
for name, text in files.items():
    path = PROJECT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")

print("Made : shop-day")
print("Data : made up")