# Puts your teammate's files into the project folder of lecture one.
# Copy it into C:\course\01, beside data, scripts and logs. Then: python start_setup.py
# The orders are for practice only. Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

ORDERS = '''Order ID,Order Date,Quantity,Status
CA-2011-100006,2013-09-07,3,Paid
CA-2011-105165,2013-09-07,13,Paid
CA-2011-109918,2013-09-07,11,Paid
CA-2011-117765,2013-09-07,11,Paid
CA-2011-122882,2013-09-07,10,Paid
CA-2011-126193,2013-09-07,13,Paid
CA-2011-131002,2013-09-07,17,Paid
CA-2011-105165,2013-09-07,13,Paid
'''

CHECK_ORDERS = '''# Reads one day of orders and counts every order once.
# Screen output is ASCII only.
import csv
import platform
import sys
from datetime import datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ORDERS = PROJECT / "data" / "orders.csv"
LOG = PROJECT / "logs" / "check_orders.txt"

if not ORDERS.exists():
    print("Missing file: data/orders.csv")
    sys.exit(1)

with open(ORDERS, newline="", encoding="utf-8-sig") as file:
    rows = list(csv.DictReader(file))

seen = set()
repeated = []
all_total = 0
correct_total = 0

for row in rows:
    quantity = int(row["Quantity"])
    all_total += quantity
    whole_row = tuple(row.values())
    if whole_row in seen:
        repeated.append(row["Order ID"])
    else:
        seen.add(whole_row)
        correct_total += quantity

lines = [
    f"Rows read      : {len(rows)}",
    f"All rows total : {all_total}",
    f"Repeated rows  : {len(repeated)}  {' '.join(repeated)}".rstrip(),
    f"Correct total  : {correct_total}",
]
for line in lines:
    print(line)

LOG.parent.mkdir(exist_ok=True)
with open(LOG, "a", encoding="ascii") as log:
    log.write(f"Run time       : {datetime.now():%Y-%m-%d %H:%M:%S}\\n")
    log.write(f"Python         : {platform.python_version()}\\n")
    log.write("\\n".join(lines) + "\\n\\n")
print("Log saved      : logs/check_orders.txt")
'''

CHECK_ENVIRONMENT = '''# Checks that this computer is ready for the course.
# Screen output is ASCII only.
import platform
import shutil
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
missing = []


def check(name, ok, detail=""):
    print(f"{'OK     ' if ok else 'MISSING'}  {name:<16}{detail}".rstrip())
    if not ok:
        missing.append(name)


print(f"System   {platform.system()} {platform.release()}")
check("Python 3.14", sys.version_info[:2] == (3, 14), platform.python_version())
check("Git", shutil.which("git") is not None)
check("VS Code", shutil.which("code") is not None)
for folder in ("data", "scripts", "logs"):
    check(f"{folder} folder", (PROJECT / folder).is_dir())
check("orders.csv", (PROJECT / "data" / "orders.csv").is_file())

if missing:
    print("NOT READY: " + ", ".join(missing))
    sys.exit(1)
print("READY")
'''

REPORT_DAY = '''# Shows which day the report is for. The day comes from outside this file.
import os

day = os.environ.get("REPORT_DAY")
if day is None:
    print("REPORT_DAY is not set")
else:
    print(f"Report day : {day}")
'''

TASK = """# Lecture one: the task

Part one: a second file, scripts/second_file.py
- When you run it, it prints two lines, like these:
  Folder : what pwd answers when you stand in the project folder
  Python : the version that python --version answers
- Write the folder the way Git Bash writes it, not the way Windows does.
- Check it: python check_setup.py --part 1

Part two: guess first, then ask for help
- In data/orders.csv, change the quantity of the order CA-2011-131002 from 17 to 20. Do not run anything yet.
- On paper: what will All rows total be, and what will Correct total be?
- Run python scripts/check_orders.py, and compare. Then put the 17 back.
- Remember the run that stopped because you stood outside the project folder.
  Write it for a teammate in a new file, logs/help.txt. Four lines, each with a name, a colon and a value:
  System, Version, Command, Result
- Check it: python check_setup.py --part 2
"""

files = {
    "data/orders.csv": ORDERS,
    "scripts/check_orders.py": CHECK_ORDERS,
    "scripts/check_environment.py": CHECK_ENVIRONMENT,
    "scripts/report_day.py": REPORT_DAY,
    "TASK.md": TASK,
}

for folder in ("data", "scripts", "logs"):
    if not (HERE / folder).is_dir():
        print(f"STOPPED: there is no folder {folder} beside this file. Nothing was changed.")
        sys.exit(1)
for name in files:
    if (HERE / name).exists():
        print(f"STOPPED: {name} is already here. Nothing was changed.")
        sys.exit(1)

for name, text in files.items():
    (HERE / name).write_text(text, encoding="ascii", newline="\n")
    print(f"Made : {name}")
print("Data : for practice only")