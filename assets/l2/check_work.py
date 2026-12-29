# Checks the work of lecture two. Run it from /c/course/02:
#   python scripts/check_work.py            for part one
#   python scripts/check_work.py --part 2   for part two
# Part two runs your two scripts with files that you have not seen, and reads the answer.
# It changes nothing. Screen output is ASCII only.
import argparse
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
ANSWERS = PROJECT / "logs" / "answers.txt"
HEADER = "Order ID,Order Date,Quantity,Status\n"
NORTH = HEADER + "N-1,2015-01-04,3,Paid\nN-2,2015-01-04,1,Cancelled\nN-3,2015-01-04,8,Paid\nN-4,2015-01-04,2,Cancelled\nN-5,2015-01-04,5,Paid\n"
SPACE = HEADER + "S-1,2015-01-05,4,Cancelled\nS-2,2015-01-05,9,Paid\nS-3,2015-01-05,7,Paid\n"
missing = []


def check(name, ok, detail=""):
    print(f"{'OK     ' if ok else 'MISSING'}  {name:<16}{detail}".rstrip())
    if not ok:
        missing.append(name)


def count(folder):
    return len(list((PROJECT / folder).glob("orders_2014-*.csv")))


def part_one():
    lines = []
    if ANSWERS.exists():
        lines = [line.split() for line in ANSWERS.read_text(encoding="ascii").splitlines()]
    check("Files in data", count("data") == 365, str(count("data")))
    check("Inbox empty", count("inbox") == 0, str(count("inbox")))
    check("Worst day", ["19", "2014-11-28"] in lines)
    check("September", ["40"] in lines)


def find_bash():
    """Git Bash, and never the bash.exe of Windows itself."""
    for path in (os.environ.get("SHELL", ""), shutil.which("bash") or ""):
        for name in (path, path + ".exe"):
            if name.lower().endswith(("bash", "bash.exe")) and Path(name).is_file() and "system32" not in name.lower():
                return name
    print("NOT READY: run this from Git Bash.")
    sys.exit(1)


def problems_of(name, answers):
    """Run one script on two files and on a name that is not there. Return what is wrong."""
    path = PROJECT / "scripts" / name
    if not path.is_file():
        return [f"There is no scripts/{name}"]
    if b"\r\n" in path.read_bytes():
        return ["Its lines end with CRLF. Choose LF in the bottom bar of VS Code, and save"]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as place:
        (Path(place) / "north.csv").write_text(NORTH, encoding="ascii", newline="\n")
        (Path(place) / "day one.csv").write_text(SPACE, encoding="ascii", newline="\n")

        def run(file):
            done = subprocess.run([find_bash(), path.as_posix(), file], cwd=place, stdin=subprocess.DEVNULL,
                                  capture_output=True, encoding="utf-8", errors="replace", timeout=30)
            return done.returncode, done.stdout.strip(), done.stderr.strip()

        for file, expected in answers.items():
            code, screen, _ = run(file)
            if screen != expected:
                return [f"Ran      : bash scripts/{name} \"{file}\"", f"Expected : {expected}", f"Found    : {screen or '(nothing)'}"]
        code, screen, errors = run("no_file.csv")
        if code == 0:
            return [f"Ran      : bash scripts/{name} no_file.csv", "Expected : an exit code that is not 0", "Found    : 0, as if all is well"]
        if not screen + errors:
            return [f"Ran      : bash scripts/{name} no_file.csv", "It stopped, and did not say why"]
    return []


def part_two():
    for name, answers in (("count_cancelled.sh", {"north.csv": "2", "day one.csv": "1"}),
                          ("count_paid.sh", {"north.csv": "3", "day one.csv": "2"})):
        problems = problems_of(name, answers)
        print(f"{'WRONG' if problems else 'OK':<7}  {name}")
        for line in problems:
            print("         " + ascii(line)[1:-1][:110])
        if problems:
            missing.append(name)


reader = argparse.ArgumentParser(prog="check_work.py", description="Check the work of lecture two")
reader.add_argument("--part", type=int, choices=(1, 2), default=1, help="the part of the lecture")
part = reader.parse_args().part

check("Python 3.14", sys.version_info[:2] == (3, 14), platform.python_version())
part_one() if part == 1 else part_two()
if missing:
    print("NOT READY: " + ", ".join(missing))
    sys.exit(1)
print("READY")