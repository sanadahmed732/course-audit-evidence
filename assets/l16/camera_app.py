# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts unfinished answers in day-report:
#   python ../camera_app.py 1   for cue 21
#   python ../camera_app.py 2   for cues 16-P18 and 16-P19
# Screen output is ASCII only.
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "day-report"

CLI = '''import argparse
import logging
import sys
import pandas as pd
from day_report.orders import Orders
from day_report.report import @NAMES@
from day_report.save import save_report
from day_report.settings import read_settings


def main():
    parser = argparse.ArgumentParser(prog="day-report", description="Report the orders of one day by region")
    parser.add_argument("path", help="the orders file, CSV")
    parser.add_argument("--config", default="config.toml", help="the settings file")
@OPTION@    args = parser.parse_args()
    try:
        settings = read_settings(args.config)
        logging.basicConfig(filename=settings.log_file, encoding="utf-8", level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
        orders = Orders(args.path, settings.max_quantity)
@EARLY@        report = by_region(orders.read(), pd.read_csv(settings.cities_file))
@PICK@    except FileNotFoundError as error:
        sys.exit(f"No file: {error.filename}")
@UNKNOWN@    save_report(report, settings.report_file)
    print(report)
    print("Kept     :", orders.kept)
    print("Rejected :", orders.rejected)
@LATE@'''

LAST = 'logging.info(f"Kept {orders.kept}, rejected {orders.rejected}")\n'

REPORT = '''import pandas as pd
from day_report.batches import in_batches
def one_part(rows, cities):
    table = pd.DataFrame(rows, columns=["order", "city", "amount"])
    table = table.merge(cities, on="city", how="left", validate="many_to_one")
    table["region"] = table["region"].fillna("No region")
    groups = table.groupby("region", as_index=False)
    return groups.agg(orders=("order", "count"), total=("amount", "sum"))
def by_region(rows, cities):
    parts = [one_part([], cities)]
    for batch in in_batches(rows, 10_000):
        parts.append(one_part(batch, cities))
    return pd.concat(parts).groupby("region", as_index=False).sum()
def pick_region(table, name):
    if name not in table["region"].tolist():
        raise ValueError(f"Unknown region: {name}")
    return table[table["region"] == name]
'''

TESTS = '''import pandas as pd
import pytest
from day_report.report import by_region, pick_region
CITIES = pd.DataFrame({"city": ["Tanta", "Cairo"], "region": ["Delta", "Capital"]})
ROWS = [
    {"order": "1", "city": "Tanta", "amount": 100},
    {"order": "2", "city": "Tanta", "amount": 50},
    {"order": "3", "city": "Cairo", "amount": 30},
]
def test_by_region():
    report = by_region(ROWS, CITIES)
    assert report["region"].tolist() == ["Capital", "Delta"]
    assert report["orders"].tolist() == [1, 2]
    assert report["total"].tolist() == [30, 150]
def test_pick_region():
    assert pick_region(by_region(ROWS, CITIES), "Delta")["total"].tolist() == [150]
def test_unknown_region():
    with pytest.raises(ValueError):
        pick_region(by_region(ROWS, CITIES), "Moon")
'''

README = '''# Day report
Reports the orders of one day by region. Needs Python 3.14 and Git Bash.
```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt -e .
day-report data/orders.csv
day-report data/orders.csv --region Delta
python -m pytest
```
## Parts
- settings.py: lectures 9 and 10
- orders.py: lectures 8, 9, 10 and 11
- batches.py: lecture 11
- save.py: lectures 8 and 11
- report.py: lectures 14 and 15
- cli.py: lectures 9 and 12
## If the data doubled
I measure first. Then report.py: it is the only step that can hold every order at once.
It already works in batches, so the next change there is the size of a batch.
'''


def cli(**pieces):
    text = CLI
    for name in ("NAMES", "OPTION", "EARLY", "PICK", "UNKNOWN", "LATE"):
        text = text.replace(f"@{name}@", pieces.get(name, ""))
    return text


files = {
    "1": {"src/day_report/cli.py": cli(NAMES="by_region", EARLY="        " + LAST)},
    "2": {
        "src/day_report/cli.py": cli(
            NAMES="by_region, pick_region", LATE="    " + LAST,
            OPTION='    parser.add_argument("--region", help="report this region only")\n',
            PICK="        if args.region:\n            report = pick_region(report, args.region)\n",
            UNKNOWN="    except ValueError as error:\n        sys.exit(str(error))\n"),
        "src/day_report/report.py": REPORT,
        "tests/test_report.py": TESTS,
        "README.md": README,
    },
}
if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not (PROJECT / "src" / "day_report" / "cli.py").exists():
    print("STOPPED: src/day_report is not here yet. Record the cues before this one first.")
    sys.exit(1)

for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
print("Ready to record")