#!/usr/bin/env python3
"""Make the two projects for lecture 13.

usage: python start_tests.py [--state start|part1end|part2start]

start      : the state the part-one film opens on (no tests in shop-tests)
part1end   : the state part one ends on (10 tests green), used by the cold open
part2start : part1end plus the modules part two needs, and the learner's first
             attempt at test_cost.py in parcel-tests
"""
import argparse
import os
import shutil

PYPROJECT_SHOP = """[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "shop-tests"
version = "0.1.0"
requires-python = ">=3.10"

[tool.setuptools.packages.find]
where = ["src"]
"""

PYPROJECT_PARCEL = """[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "parcel-tests"
version = "0.1.0"
requires-python = ">=3.10"

[tool.setuptools.packages.find]
where = ["src"]
"""

README_SHOP = """# shop-tests

The rules the code has to follow.

1. A price is written as a number and the word EGP.
2. A comma separates the thousands: 1,250 EGP is one thousand two hundred and fifty.
3. A price is zero or more. A negative price is not a price.
"""

CONVERT_START = '''def to_number(text):
    text = text.replace("EGP", "").strip()
    number = float(text.replace(",", "."))
    return number
'''

CONVERT_FIXED = '''def to_number(text):
    text = text.replace("EGP", "").strip()
    number = float(text.replace("EGP", "").replace(",", ""))
    if number < 0:
        raise ValueError(f"Not a price: {text}")
    return number
'''

DEMO_SHOP = '''from shop_convert.convert import to_number

print("45.50 EGP ->", to_number("45.50 EGP"))
print("1,250 EGP ->", to_number("1,250 EGP"))
'''

DEMO_RATE = '''from shop_convert.money import to_egp

try:
    print("10 USD ->", to_egp(10, "USD"))
except Exception as error:
    print("No rate :", type(error).__name__)
'''

RATES_SHOP = '''import json
from urllib.request import urlopen


def fetch_rate(currency):
    url = "https://rates.example/api/" + currency.lower()
    with urlopen(url, timeout=10) as response:
        return json.load(response)["egp"]
'''

MONEY_SHOP = '''from shop_convert.rates import fetch_rate


def to_egp(amount, currency):
    rate = fetch_rate(currency)
    return amount * rate
'''

TABLE_SHOP = '''import csv

from shop_convert.convert import to_number


def read_prices(path):
    prices = {}
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            prices[row["product"]] = to_number(row["price"])
    return prices
'''

PRICES_CSV = '''product,price
Tea,45.50 EGP
Rice,"1,250 EGP"
Soap,20 EGP
'''

TEST_CONVERT = '''from shop_convert.convert import to_number


def test_plain_price():
    assert to_number("45.50 EGP") == 45.5


def test_thousands():
    assert to_number("1,250 EGP") == 1250


def test_big_order():
    assert to_number("12,000 EGP") == 12000
'''

TEST_PRICES = '''import pytest

from shop_convert.convert import to_number


@pytest.mark.parametrize("text, number", [
    ("45.50 EGP", 45.5),
    ("1,250 EGP", 1250),
    ("1,250.50 EGP", 1250.5),
    ("0 EGP", 0)])
def test_good_prices(text, number):
    assert to_number(text) == number


@pytest.mark.parametrize("text", ["", "free", "-5 EGP"])
def test_bad_prices(text):
    with pytest.raises(ValueError):
        to_number(text)
'''

TEST_TABLE = '''import pytest

from shop_convert.table import read_prices


@pytest.fixture
def prices_file(tmp_path):
    path = tmp_path / "prices.csv"
    path.write_text('product,price\\nTea,45.50 EGP\\nRice,"1,250 EGP"\\n', encoding="utf-8")
    return path


def test_reads_prices(prices_file):
    assert read_prices(prices_file) == {"Tea": 45.5, "Rice": 1250}
'''

TEST_MONEY = '''from unittest.mock import patch

from shop_convert.money import to_egp


def test_ten_dollars():
    with patch("shop_convert.money.fetch_rate", return_value=50.0) as fake:
        assert to_egp(10, "USD") == 500
    fake.assert_called_once_with("USD")
'''

PYPROJECT_PARCEL_BODY = PYPROJECT_PARCEL

TASK_MD = '''# parcel-tests

## Part one

Write the tests for `to_grams` in `src/parcel/weight.py`.

- Good rows: a table of weights that should come back as grams.
- Bad rows: a table of inputs that should be refused with `ValueError`.

Then run:

    python ../check_tests.py --part 1

## Part two

`ship_cost` in `src/parcel/cost.py` takes the weight of a parcel and the city it
is going to. The price per kilo comes from `fetch_price`, which asks a site on
the network.

Write `tests/test_cost.py` with one test for `ship_cost`.

- The test must not go out to the network.
- The test must say which city the source was asked about.

Then run:

    python ../check_tests.py --part 2
'''

WEIGHT_BUGGY = '''def to_grams(text):
    number = text.lower().replace("kg", "").strip()
    if not number:
        raise ValueError(f"Not a weight: {text}")
    number = float(number)
    if number < 0:
        raise ValueError(f"Not a weight: {text}")
    if number < 10:
        # light parcels are counted in whole kilos
        return int(number) * 1000
    return int(number * 1000)
'''

WEIGHT_FIXED = '''def to_grams(text):
    number = text.lower().replace("kg", "").strip()
    if not number:
        raise ValueError(f"Not a weight: {text}")
    number = float(number)
    if number < 0:
        raise ValueError(f"Not a weight: {text}")
    if number < 10:
        # light parcels are counted in whole kilos
        return round(number * 1000)
    return int(number * 1000)
'''

RATES_PARCEL = '''import json
from urllib.request import urlopen


def fetch_price(city):
    url = "https://prices.example/api/" + city.lower()
    with urlopen(url, timeout=10) as response:
        return json.load(response)["egp"]
'''

COST_PARCEL = '''from parcel.weight import to_grams
from parcel.rates import fetch_price


def ship_cost(weight_text, city):
    grams = to_grams(weight_text)
    price = fetch_price(city)
    return grams / 1000 * price
'''

TEST_WEIGHT = '''import pytest

from parcel.weight import to_grams


@pytest.mark.parametrize("text, grams", [
    ("0 kg", 0),
    ("1 kg", 1000),
    ("2 kg", 2000),
    ("3 kg", 3000),
    ("4 kg", 4000),
])
def test_good_weights(text, grams):
    assert to_grams(text) == grams


@pytest.mark.parametrize("text", ["", "heavy", "-1 kg"])
def test_bad_weights(text):
    with pytest.raises(ValueError):
        to_grams(text)
'''

TEST_COST_WRONG = '''from unittest.mock import patch

from parcel.cost import ship_cost


def test_cost_of_one_parcel():
    with patch("parcel.rates.fetch_price", return_value=40.0) as fake:
        assert ship_cost("2 kg", "Tanta") == 80.0
'''

TEST_COST_RIGHT = '''from unittest.mock import patch

from parcel.cost import ship_cost


def test_cost_of_one_parcel():
    with patch("parcel.cost.fetch_price", return_value=40.0) as fake:
        assert ship_cost("2 kg", "Tanta") == 80.0
    fake.assert_called_once_with("Tanta")
'''


def shop_files(state):
    files = {
        "README.md": README_SHOP,
        "pyproject.toml": PYPROJECT_SHOP,
        "demo.py": DEMO_SHOP,
        "demo_rate.py": DEMO_RATE,
        "data/prices.csv": PRICES_CSV,
        "src/shop_convert/__init__.py": "",
        "src/shop_convert/convert.py": CONVERT_START,
        "src/shop_convert/rates.py": RATES_SHOP,
        "src/shop_convert/money.py": MONEY_SHOP,
        "src/shop_convert/table.py": TABLE_SHOP,
    }
    if state == "start":
        return files
    files["src/shop_convert/convert.py"] = CONVERT_FIXED
    files["tests/test_convert.py"] = TEST_CONVERT
    files["tests/test_prices.py"] = TEST_PRICES
    return files


def parcel_files(state):
    files = {
        "TASK.md": TASK_MD,
        "pyproject.toml": PYPROJECT_PARCEL,
        "src/parcel/__init__.py": "",
        "src/parcel/weight.py": WEIGHT_BUGGY,
        "src/parcel/rates.py": RATES_PARCEL,
        "src/parcel/cost.py": COST_PARCEL,
        "tests/test_weight.py": TEST_WEIGHT,
    }
    if state == "start":
        return files
    files["src/parcel/weight.py"] = WEIGHT_FIXED
    if state == "part2start":
        files["tests/test_cost.py"] = TEST_COST_WRONG
    return files


def write_tree(root, files):
    if os.path.isdir(root):
        shutil.rmtree(root)
    for rel, text in files.items():
        path = os.path.join(root, rel.replace("/", os.sep))
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    empty = os.path.join(root, "tests")
    os.makedirs(empty, exist_ok=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", default="start", choices=["start", "part1end", "part2start"])
    args = parser.parse_args()
    write_tree("shop-tests", shop_files(args.state))
    print("Made : shop-tests")
    write_tree("parcel-tests", parcel_files(args.state))
    print("Made : parcel-tests")
    print("Data : made up")


if __name__ == "__main__":
    main()
