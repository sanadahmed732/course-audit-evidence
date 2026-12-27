# Checks the split of old-report. Run it from inside old-report.
# It runs the old program and the new one on its own day and compares the answer.
# Screen output is ASCII only.
import json
import platform
import subprocess
import sys
from pathlib import Path

PROJECT = Path.cwd()
REPORT = PROJECT / "report"
not_ready = []


def show(state, name, detail=""):
    print(f"{state:<8} {name:<16}{detail}".rstrip())
    if state != "OK":
        not_ready.append(name)


def defines(path, function):
    """True when the file exists and defines the function."""
    if not path.exists():
        return False
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    return ("def " + function) in text


def run(script, typed):
    """Run a program with the typed orders and return its lines."""
    done = subprocess.run(
        [sys.executable, "-B", str(script)],
        input=typed, capture_output=True, text=True, timeout=10,
        cwd=str(PROJECT),
    )
    return done.stdout.splitlines()


def day_line(lines):
    for line in lines:
        if line.startswith("Day :"):
            return line
    return ""


if not (PROJECT / "old_report.py").exists() or not REPORT.is_dir():
    print("NOT READY: run this inside old-report, after the split")
    sys.exit(1)

right_python = sys.version_info[:2] == (3, 14)
show("OK" if right_python else "WRONG", "Python 3.14", platform.python_version())

for name, function in (("reading.py", "read_orders"), ("screen.py", "show_day")):
    path = REPORT / name
    if not path.exists():
        show("MISSING", name)
    elif defines(path, function):
        show("OK", name)
    else:
        show("WRONG", name)

sums = None
for candidate in ("totals.py", "utils.py"):
    if (REPORT / candidate).exists():
        sums = candidate
        break
if sums is None:
    show("MISSING", "totals.py")
elif sums == "totals.py":
    show("OK", "totals.py")
else:
    show("WRONG", "utils.py")
    print("         The name does not say its job")

main = PROJECT / "main.py"
if not main.exists():
    show("MISSING", "main.py")
else:
    try:
        old = run(PROJECT / "old_report.py", "Rice 5 kg,100\n\n")
        new = run(main, "Rice 5 kg,100\n\n")
    except subprocess.TimeoutExpired:
        show("WRONG", "main.py")
        print("         Stopped  : still running after 10 seconds")
        old = new = None
    else:
        if not new or new[0] != "Daily report":
            show("WRONG", "main.py")
            print("         It printed nothing, or the wrong first line")
        else:
            show("OK", "main.py")

if old is not None and new is not None:
    if old == new:
        show("OK", "same output")
    else:
        show("WRONG", "same output")
        print("         Typed    : one order of 100 units")
        print(f"         Old      : {day_line(old) or 'nothing'}")
        print(f"         New      : {day_line(new) or 'nothing'}")

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")
