# Checks the exercises of lecture fifteen. Run it from inside branch-report:
#   python ../check_transform.py --part 1
#   python ../check_transform.py --part 2
# It calls YOUR functions with files of its own, which you have not seen, and compares the result.
# Your files are not changed. Screen output is ASCII only.
import argparse
import contextlib
import importlib
import importlib.util
import io
import platform
import sys
import tempfile
import warnings
from pathlib import Path

FIRST = """sale,day,branch,amount
1,04/12/2025,North one,100
2,06/12/2025,North two,40.5
3,09/12/2025,North nine,15
"""
SECOND = """sale,day,branch,amount
4,03/01/2026,North one,60
5,12/12/2025,North one,30
6,08/01/2026,North six,200
7,11/01/2026,North two,9.5
8,11/01/2026,North one,60
"""
BRANCHES = """branch,region
North one,East
North two,East
North six,West
North one,East
North ten,South
"""
REGIONS = {4: "East", 5: "East", 6: "West", 7: "East", 8: "East"}
FIRST_REGIONS = {1: "East", 2: "East", 3: "missing"}
BY_REGION = {"first": [("East", 2, 140.5), ("No region", 1, 15)], "second": [("East", 4, 159.5), ("West", 1, 200)]}
COLUMNS = ["month", "region", "sales", "total"]
REPORT = [
    ("2025-12", "East", 3, 170.5),
    ("2025-12", "No region", 1, 15),
    ("2026-01", "East", 3, 129.5),
    ("2026-01", "West", 1, 200),
]
TOTAL = 515
not_ready = []


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        print("         " + ascii(line)[1:-1][:110], flush=True)
    if problems:
        not_ready.append(name)


def call(work):
    """Run the learner's code quietly. Return its answer, and what stopped it."""
    with warnings.catch_warnings(), contextlib.redirect_stdout(io.StringIO()):
        warnings.simplefilter("ignore")
        try:
            return work(), []
        except (Exception, SystemExit) as error:
            text = (str(error).strip() or "no message").splitlines()[0]
            return None, [f"Stopped  : {type(error).__name__}: {text}"]


def load(name, functions):
    """Import regions.py or report.py from this folder."""
    if not Path(f"{name}.py").exists():
        show(f"{name}.py", [f"There is no {name}.py here"])
        return None
    module, stopped = call(lambda: importlib.import_module(name))
    missing = [one for one in functions if not callable(getattr(module, one, None))]
    problems = stopped or ([f"There is no function {missing[0]} in it"] if missing else [])
    show(f"{name}.py", problems)
    return None if problems else module


def plain(value):
    """A value as it is easy to read and compare: missing, a number, or text."""
    if pandas.isna(value):
        return "missing"
    return value if isinstance(value, str) else f"{float(value):g}"


def table_of(answer, columns):
    """The learner's answer as a table that has these columns, or what is wrong with it."""
    if not isinstance(answer, pandas.DataFrame):
        return None, ["Expected : a table", f"Found    : {type(answer).__name__}"]
    lost = [one for one in columns if one not in answer.columns]
    if lost:
        return None, [f"There is no column {lost[0]}", f"Found columns : {', '.join(map(str, answer.columns))}"]
    return answer, []


def check_joined(table, regions, amount):
    if len(table) != len(regions):
        return [f"Sales in the file   : {len(regions)}", f"Rows after the join : {len(table)}"]
    found = {int(sale): plain(region) for sale, region in zip(table["sale"], table["region"])}
    for sale, region in regions.items():
        if found.get(sale) != region:
            return [f"Sale {sale}, region", f"Expected : {region}", f"Found    : {found.get(sale, 'the sale is not there')}"]
    return [] if table["amount"].sum() == amount else ["The amounts are not as in the file"]


def compare_rows(rows, expected, columns):
    """The first thing that is not as expected."""
    for number, right in enumerate(expected, 1):
        if number > len(rows):
            return [f"Row {number} is missing : {', '.join(map(plain, right))}"]
        for column, found, wanted in zip(columns, rows[number - 1], right):
            if plain(found) != plain(wanted):
                return [f"Row {number}, {column}", f"Expected : {plain(wanted)}", f"Found    : {plain(found)}"]
    if len(rows) > len(expected):
        return [f"Expected : {len(expected)} rows", f"Found    : {len(rows)} rows. The extra one: {', '.join(map(plain, rows[len(expected)]))}"]
    return []


def part_one(folder, paths):
    module = load("regions", ("joined", "by_region"))
    if not module:
        return
    first, second, branches = paths
    for name, path, regions, amount in (("first", first, FIRST_REGIONS, 155.5), ("second", second, REGIONS, 359.5)):
        answer, stopped = call(lambda: module.joined(path, branches))
        if not stopped:
            answer, stopped = table_of(answer, ["sale", "amount", "region"])
        show(f"joined, {name} file", stopped or check_joined(answer, regions, amount))
        answer, stopped = call(lambda: module.by_region(path, branches))
        if not stopped:
            answer, stopped = table_of(answer, ["region", "sales", "total"])
        if not stopped:
            rows = list(answer[["region", "sales", "total"]].itertuples(index=False, name=None))
            stopped = compare_rows(sorted(rows, key=lambda row: plain(row[0])), BY_REGION[name], ["region", "sales", "total"])
        show(f"by_region, {name} file", stopped)


def check_total(table):
    if "total" not in table.columns or not pandas.api.types.is_numeric_dtype(table["total"]):
        return ["There is no column total with numbers in it"]
    found = table["total"].sum()
    if abs(found - TOTAL) < 0.001:
        return []
    why = "Is there a total row in the report?" if abs(found - 2 * TOTAL) < 0.001 else "Some sales count more than once" if found > TOTAL else "Some sales are missing from the total"
    return [f"The sales files add up to  : {TOTAL}", f"The column total adds up to : {found:g}", why]


def check_report(table):
    if list(table.columns) != COLUMNS:
        return [f"Expected columns : {', '.join(COLUMNS)}", f"Found columns    : {', '.join(table.columns)}"]
    return compare_rows(list(table.itertuples(index=False, name=None)), REPORT, COLUMNS)


def part_two(folder, paths):
    module = load("report", ("report",))
    if not module:
        return
    first, second, branches = paths
    target = folder / "north_report.csv"
    before = [path.read_bytes() for path in paths]
    _, stopped = call(lambda: module.report([first, second], branches, target))
    if not stopped and not target.exists():
        stopped = ["It did not write the file target"]
    if not stopped:
        try:
            table = pandas.read_csv(target)
        except Exception as error:
            stopped = [f"The file target is not a table. {type(error).__name__}"]
    show("the total", stopped or check_total(table))
    show("the report", stopped or check_report(table))
    show("the source files", [] if [path.read_bytes() for path in paths] == before else ["They changed. Write to target only"])


reader = argparse.ArgumentParser(prog="check_transform.py", description="Check the exercises of lecture fifteen")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("data/branches.csv").exists():
    print("NOT READY: this is not branch-report. Check pwd.")
    sys.exit(1)
if not importlib.util.find_spec("pandas"):
    print("NOT READY: pandas is not installed here. Is (.venv) on?")
    sys.exit(1)

import pandas

show(f"Python 3.14      {platform.python_version()}",
     [] if sys.version_info[:2] == (3, 14) else ["Use Python 3.14"])
show(f"pandas 3         {pandas.__version__}", [] if pandas.__version__.startswith("3.") else ["Install from needs.txt"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path.cwd()))
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as place:
    files = []
    for file_name, text in (("north_a.csv", FIRST), ("north_b.csv", SECOND), ("north_branches.csv", BRANCHES)):
        files.append(Path(place) / file_name)
        files[-1].write_text(text, encoding="utf-8")
    (part_one if part == 1 else part_two)(Path(place), files)

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")