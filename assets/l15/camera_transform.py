# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts unfinished answers in branch-report:
#   python ../camera_transform.py 1   for cue 21
#   python ../camera_transform.py 2   for cues 15-P20 and 15-P21
# Screen output is ASCII only.
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "branch-report"

REGIONS = '''import pandas as pd
def joined(sales, branches):
    sales = pd.read_csv(sales)
    branches = pd.read_csv(branches)
    return sales.merge(branches, on="branch", how="left")
def by_region(sales, branches):
    table = joined(sales, branches)
    table["region"] = table["region"].fillna("No region")
    groups = table.groupby("region", as_index=False)
    return groups.agg(sales=("sale", "count"), total=("amount", "sum"))
'''

REPORT = '''import pandas as pd
def report(files, branches, target):
    sales = pd.concat([pd.read_csv(name) for name in files], ignore_index=True)
    day = pd.to_datetime(sales["day"])
    sales["month"] = day.dt.strftime("%Y-%m")
    branches = pd.read_csv(branches).drop_duplicates()
    table = sales.merge(branches, on="branch", how="left", validate="many_to_one")
    table["region"] = table["region"].fillna("No region")
    groups = table.groupby(["month", "region"], as_index=False)
    result = groups.agg(sales=("sale", "count"), total=("amount", "sum"))
    result.loc[len(result)] = ["All", "All", result["sales"].sum(), result["total"].sum()]
    result.to_csv(target, index=False)
'''

files = {"1": ("regions.py", REGIONS), "2": ("report.py", REPORT)}
if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not (PROJECT / "TASK.md").exists():
    print("STOPPED: branch-report is not here. Run start_transform.py first.")
    sys.exit(1)

name, text = files[sys.argv[1]]
(PROJECT / name).write_text(text, encoding="ascii", newline="\n")
print("Ready to record")