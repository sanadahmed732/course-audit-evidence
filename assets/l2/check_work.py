# Checks the work of this lecture. Screen output is ASCII only.
import platform
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ANSWERS = PROJECT / "logs" / "answers.txt"
missing = []


def check(name, ok, detail=""):
    print(f"{'OK     ' if ok else 'MISSING'}  {name:<16}{detail}".rstrip())
    if not ok:
        missing.append(name)


def count(folder):
    return len(list((PROJECT / folder).glob("orders_2014-*.csv")))


lines = []
if ANSWERS.exists():
    lines = [line.split() for line in ANSWERS.read_text(encoding="ascii").splitlines()]

check("Python 3.14", sys.version_info[:2] == (3, 14), platform.python_version())
check("Files in data", count("data") == 365, str(count("data")))
check("Inbox empty", count("inbox") == 0, str(count("inbox")))
check("Worst day", ["19", "2014-11-28"] in lines)
check("September", ["40"] in lines)

if missing:
    print("NOT READY: " + ", ".join(missing))

    sys.exit(1)
print("READY")
