# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts unfinished tests in parcel-tests:
#   python ../camera_tests.py 1   for cues 20 and 21
#   python ../camera_tests.py 2   for cues 13-P17 and 13-P18
# Screen output is ASCII only.
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "parcel-tests"

WEIGHT = '''import pytest
from parcel.weight import to_grams
@pytest.mark.parametrize("text, grams", [
    ("2 kg", 2000),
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

COST = '''from unittest.mock import patch
from parcel.cost import ship_cost
def test_cost_of_one_parcel():
    with patch("parcel.prices.fetch_price", return_value=40.0) as fake:
        assert ship_cost("2.5 kg", "Tanta") == 100
'''


files = {"1": ("test_weight.py", WEIGHT), "2": ("test_cost.py", COST)}
if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not (PROJECT / "tests").is_dir():
    print("STOPPED: parcel-tests is not here. Run start_tests.py first.")
    sys.exit(1)

name, text = files[sys.argv[1]]
(PROJECT / "tests" / name).write_text(text, encoding="ascii", newline="\n")
print("Ready to record")