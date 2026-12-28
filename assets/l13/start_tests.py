# Makes the two practice projects for lecture thirteen. All data is made up.
# The two web addresses are made up too: nobody is there. Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

CARD = """[build-system]
requires = ["setuptools>=77"]
build-backend = "setuptools.build_meta"

[project]
name = "@NAME@"
version = "0.1.0"
requires-python = ">=3.14"
"""

IGNORE = """.venv/
*.egg-info/
__pycache__/
.pytest_cache/
"""

SHOP_RULES = """# Shop prices: the rules

- A price is text, such as 1,250.50 EGP
- A comma separates the thousands. A dot comes before the piasters.
- A price is zero or more. Anything else is a ValueError.
"""

CONVERT = '''def to_number(text):
    """Turn a price such as 45.50 EGP into a number."""

    number = float(text.replace("EGP", "").replace(",", "."))
    return number
'''

TABLE = '''import csv
from pathlib import Path

from shop_convert.convert import to_number


def read_prices(path):
    """Read a CSV file with the columns product and price."""
    with Path(path).open(encoding="utf-8", newline="") as file:
        return {row["product"]: to_number(row["price"]) for row in csv.DictReader(file)}
'''

RATES = '''import json
from urllib.request import urlopen

ADDRESS = "https://rates.example/"  # made up: nobody is there


def fetch_rate(currency):
    """Ask the outside source for one rate, over the network."""
    with urlopen(ADDRESS + currency, timeout=5) as answer:
        return json.load(answer)["rate"]
'''

MONEY = '''from shop_convert.rates import fetch_rate


def to_egp(amount, currency):

    """Turn an amount of foreign money into pounds."""
    return round(amount * fetch_rate(currency), 2)
'''

DEMO = '''from shop_convert.convert import to_number

for text in ("45.50 EGP", "1,250 EGP"):
    print(text, "->", to_number(text))
'''

DEMO_RATE = '''from shop_convert.money import to_egp

try:
    print("10 USD ->", to_egp(10, "USD"))
except OSError as error:
    print("No rate :", type(error).__name__)
'''

PRICES = """product,price
Tea,45.50 EGP
Rice,"1,250 EGP"
Oil,90 EGP
"""

WEIGHT = '''def to_grams(text):
    """Turn a weight such as 250 g into whole grams."""
    parts = text.lower().split()
    if len(parts) != 2 or parts[1] not in ("kg", "g"):
        raise ValueError(f"Not a weight: {text}")
    number = float(parts[0])
    if number <= 0:
        raise ValueError(f"Not a weight: {text}")

    if parts[1] == "kg":
        return int(number) * 1000
    return round(number)
'''

PARCEL_PRICES = '''import json
from urllib.request import urlopen

ADDRESS = "https://parcels.example/"  # made up: nobody is there


def fetch_price(city):
    """Ask the outside source for the price of one kg to this city, over the network."""
    with urlopen(ADDRESS + city, timeout=5) as answer:
        return json.load(answer)["price"]
'''

COST = '''from parcel.prices import fetch_price
from parcel.weight import to_grams


def ship_cost(weight, city):
    """The price of sending one parcel."""
    return round(to_grams(weight) / 1000 * fetch_price(city), 2)
'''

TASK = """# Parcel: the task

The rules
- A weight is a number and a unit, such as 2.5 kg or 250 g. Capital letters are fine.
- to_grams gives whole grams. 2.5 kg is 2500.
- A weight is more than zero. Anything else is a ValueError.

- ship_cost is the weight in kg, times the price of one kg to that city.

Part one: tests/test_weight.py
- One parametrized test for good weights, with 4 rows or more.
- One parametrized test for bad weights, with 3 rows or more.
- There is one mistake in src/parcel/weight.py. Your tests find it. Then fix it.

Part two: tests/test_cost.py
- One test for ship_cost. The price comes from a mock, so it never touches the network.
- The test also says which city the source was asked about.
"""

projects = {
    "shop-tests/README.md": SHOP_RULES,
    "shop-tests/pyproject.toml": CARD.replace("@NAME@", "shop-tests"),
    "shop-tests/.gitignore": IGNORE,
    "shop-tests/demo.py": DEMO,
    "shop-tests/demo_rate.py": DEMO_RATE,
    "shop-tests/data/prices.csv": PRICES,
    "shop-tests/src/shop_convert/__init__.py": "",
    "shop-tests/src/shop_convert/convert.py": CONVERT,
    "shop-tests/src/shop_convert/table.py": TABLE,
    "shop-tests/src/shop_convert/rates.py": RATES,
    "shop-tests/src/shop_convert/money.py": MONEY,
    "parcel-tests/TASK.md": TASK,
    "parcel-tests/pyproject.toml": CARD.replace("@NAME@", "parcel-tests"),
    "parcel-tests/.gitignore": IGNORE,
    "parcel-tests/src/parcel/__init__.py": "",
    "parcel-tests/src/parcel/weight.py": WEIGHT,
    "parcel-tests/src/parcel/prices.py": PARCEL_PRICES,
    "parcel-tests/src/parcel/cost.py": COST,
}


for name in ("shop-tests", "parcel-tests"):
    if (HERE / name).exists():
        print(f"STOPPED: {name} is already here. Nothing was changed.")
        sys.exit(1)

for name, text in projects.items():
    path = HERE / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")
for name in ("shop-tests", "parcel-tests"):
    (HERE / name / "tests").mkdir()

print("Made : shop-tests, parcel-tests")
print("Data : made up")