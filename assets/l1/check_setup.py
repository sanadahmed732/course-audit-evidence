# Checks the exercises of lecture one. Run it from the project folder, /c/course/01:
#   python check_setup.py --part 1
#   python check_setup.py --part 2
# It runs your files and reads what they print. It changes nothing. Screen output is ASCII only.
import argparse
import csv
import os
import platform
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = {
    "CA-2011-100006": "3", "CA-2011-105165": "13", "CA-2011-109918": "11", "CA-2011-117765": "11",
    "CA-2011-122882": "10", "CA-2011-126193": "13", "CA-2011-131002": "17",
}
not_ready = []


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}")
    for line in problems:
        print("         " + ascii(line)[1:-1][:110])
    if problems:
        not_ready.append(name)


def bash_path(path):
    """C:\\course\\01 in Windows is /c/course/01 in Git Bash."""
    text = path.as_posix()
    return f"/{text[0].lower()}{text[2:]}" if path.drive else text


def run(name):
    """What the file prints, line by line, and the last line of its error."""
    done = subprocess.run([sys.executable, str(HERE / "scripts" / name)], cwd=HERE, capture_output=True,
                          env=os.environ | {"PYTHONIOENCODING": "utf-8"},
                          encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, timeout=30)
    lines = [line.strip() for line in done.stdout.splitlines() if line.strip()]
    return lines, done.stderr.strip().splitlines()[-1:]


def pair(line):
    """'Folder : /c/course/01' gives ('folder', '/c/course/01')."""
    name, _, value = line.partition(":")
    return name.strip().lower(), value.strip()


def printed(name, expected):
    """Compare what a file prints with what it should print."""
    if not (HERE / "scripts" / name).is_file():
        elsewhere = [path.parent.name for path in HERE.glob(f"*/{name}")] + (["the project folder"] if (HERE / name).exists() else [])
        return [f"It is in {elsewhere[0]}. Its place is scripts" if elsewhere else f"There is no scripts/{name}"]
    lines, error = run(name)
    if error:
        return [f"It stopped : {error[0]}"]
    for number, right in enumerate(expected):
        found = lines[number] if number < len(lines) else "(nothing)"
        same = pair(found)[0] == pair(right)[0] and pair(found)[1].lower() == pair(right)[1].lower()
        if not same:
            return [f"Line {number + 1}", f"Expected : {right}", f"Found    : {found}"]
    return [] if len(lines) == len(expected) else [f"It prints {len(lines)} lines, not {len(expected)}"]


def part_one():
    show("three folders", [f"There is no folder {one}" for one in ("data", "scripts", "logs") if not (HERE / one).is_dir()])
    show("first_file.py", printed("first_file.py", ["Environment ready"]))
    show("second_file.py", printed("second_file.py", [f"Folder : {bash_path(HERE)}", f"Python : {platform.python_version()}"]))


def original_data():
    path = HERE / "data" / "orders.csv"
    if not path.is_file():
        return ["There is no data/orders.csv"]
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    if len(rows) != 8:
        return ["Rows expected : 8", f"Rows found    : {len(rows)}"]
    for row in rows:
        order, found = row.get("Order ID"), row.get("Quantity")
        if order not in ORIGINAL:
            return [f"This order did not arrive in the file : {order}"]
        if found != ORIGINAL[order]:
            return [f"Order {order}, Quantity", f"It arrived as : {ORIGINAL[order]}", f"Now it is     : {found}"]
    return []


def log_has_the_exercise():
    path = HERE / "logs" / "check_orders.txt"
    text = path.read_text(encoding="ascii", errors="replace") if path.is_file() else ""
    if re.search(r"^Correct total\s*: 81$", text, re.MULTILINE):
        return []
    return ["No run with the quantity 20 in it", "Change it, save, run check_orders.py, and put the 17 back"]


def help_request():
    path = HERE / "logs" / "help.txt"
    if not path.is_file():
        return ["There is no logs/help.txt"]
    found = dict(pair(line) for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines() if ":" in line)
    rules = [
        ("System", platform.system().lower() in found.get("system", "").lower(), f"{platform.system()}, and its number"),
        ("Version", found.get("version", "").lower().removeprefix("python").strip() == platform.python_version(), platform.python_version()),
        ("Command", found.get("command") == "python scripts/check_orders.py", "the command as you typed it"),
        ("Result", "no such file" in found.get("result", "").lower(), "the end of the error, No such file or directory"),
    ]
    for name, right, wanted in rules:
        if not right:
            return [name, f"Expected : {wanted}", f"Found    : {found.get(name.lower()) or '(nothing)'}"]
    return []


def part_two():
    show("data/orders.csv", original_data())
    show("logs/check_orders.txt", log_has_the_exercise())
    show("logs/help.txt", help_request())


reader = argparse.ArgumentParser(prog="check_setup.py", description="Check the exercises of lecture one")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

show(f"Python 3.14      {platform.python_version()}", [] if sys.version_info[:2] == (3, 14) else ["Use Python 3.14"])
part_one() if part == 1 else part_two()
if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")