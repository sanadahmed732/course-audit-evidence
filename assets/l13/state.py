# Off-camera state for the lecture-thirteen takes. Not part of the lesson.
#   python state.py --to part1end      the projects as part one leaves them
#   python state.py --to part2parcel   part1end plus the first attempt at test_cost.py
# Run it from /c/course/13 after start_tests.py has made the two projects.
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHOP = HERE / "shop-tests"
PARCEL = HERE / "parcel-tests"

CONVERT_FIXED = '''def to_number(text):
    """Turn a price such as 45.50 EGP into a number."""

    number = float(text.replace("EGP", "").replace(",", ""))
    if number < 0:
        raise ValueError(f"Not a price: {text}")
    return number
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

TEST_WEIGHT = '''import pytest
from parcel.weight import to_grams
@pytest.mark.parametrize("text, grams", [
    ("2 kg", 2000),
    ("2.5 kg", 2500),
    ("10 kg", 10000),
    ("250 g", 250),
    ("1 KG", 1000)])
def test_good_weights(text, grams):
    assert to_grams(text) == grams
@pytest.mark.parametrize("text", ["", "heavy", "3 boxes", "-2 kg"])
def test_bad_weights(text):
    with pytest.raises(ValueError):
        to_grams(text)
'''

TEST_COST = '''from unittest.mock import patch
from parcel.cost import ship_cost
def test_cost_of_one_parcel():
    with patch("parcel.prices.fetch_price", return_value=40.0) as fake:
        assert ship_cost("2.5 kg", "Tanta") == 100
'''


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")


def part1end():
    write(SHOP / "src" / "shop_convert" / "convert.py", CONVERT_FIXED)
    write(SHOP / "tests" / "test_convert.py", TEST_CONVERT)
    write(SHOP / "tests" / "test_prices.py", TEST_PRICES)
    weight = PARCEL / "src" / "parcel" / "weight.py"
    text = weight.read_text(encoding="ascii")
    text = text.replace("        return int(number) * 1000", "        return round(number * 1000)")
    weight.write_text(text, encoding="ascii", newline="\n")
    write(PARCEL / "tests" / "test_weight.py", TEST_WEIGHT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--to", required=True, choices=["part1end", "part2parcel"])
    args = parser.parse_args()
    part1end()
    if args.to == "part2parcel":
        write(PARCEL / "tests" / "test_cost.py", TEST_COST)
    print("STATE : " + args.to)


if __name__ == "__main__":
    main()
