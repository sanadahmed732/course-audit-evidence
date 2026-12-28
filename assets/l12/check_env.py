# Checks the exercise of part one of lecture twelve. Run it from inside stock-alert.
# It looks at .venv, compares requirements.txt with what is really installed in it,
# and runs stock_alert.py with it. Screen output is ASCII only.
import os
import platform
import re
import subprocess
import sys
from pathlib import Path

VENV = Path(".venv")
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
PIN = re.compile(r"[A-Za-z0-9._-]+==[^=<>~!*,;\s]+")
not_ready = []


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}")
    for line in problems:
        print("         " + ascii(line)[1:-1])
    if problems:
        not_ready.append(name)


def run(*what):
    settings = {key: value for key, value in os.environ.items() if key not in ("VIRTUAL_ENV", "PYTHONPATH", "__PYVENV_LAUNCHER__")}
    done = subprocess.run([str(PYTHON), "-B", *what], env=settings, stdin=subprocess.DEVNULL,
                          capture_output=True, encoding="utf-8", errors="replace", timeout=60)
    return done.returncode, done.stdout, done.stderr


def packages(text):

    """The lines of a requirements file, without comments and empty lines."""
    lines = [line.split("#")[0].strip() for line in text.splitlines()]
    return [line for line in lines if line]


def key(line):
    name, _, version = line.partition("==")
    return re.sub(r"[-_.]+", "-", name).lower(), version


def environment():
    if not (VENV / "pyvenv.cfg").exists() or not PYTHON.exists():
        return ["There is no virtual environment named .venv here"]
    if "include-system-site-packages = true" in (VENV / "pyvenv.cfg").read_text(encoding="utf-8"):
        return ["It sees the packages of the computer. Make it without --system-site-packages"]
    return []


def pins():
    path = Path("requirements.txt")
    if not path.exists():
        return ["There is no requirements.txt here"]
    lines = packages(path.read_text(encoding="utf-8", errors="replace"))
    for line in lines:
        if not PIN.fullmatch(line):
            return [f"Found    : {line}", "Expected : name==version. This line is not a pin"]
    installed = packages(run("-m", "pip", "freeze", "--exclude-editable")[1])
    written = {key(line) for line in lines}
    for line in installed:
        if key(line) not in written:
            return [f"Installed : {line}", "That line is not in requirements.txt"]
    for line in lines:

        if key(line) not in {key(other) for other in installed}:
            return [f"Written  : {line}", "That is not what is installed in .venv"]
    return []


def program():
    code, screen, errors = run("stock_alert.py")
    if code == 0 and "Pasta 400 g" in screen:
        return []
    return ["stock_alert.py does not show a table", f"Last line: {((errors or screen).strip().splitlines() or ['(nothing)'])[-1]}"]


if not Path("needs.txt").exists():
    print("NOT READY: needs.txt is not here. Check pwd.")
    sys.exit(1)

show(f"Python 3.14      {platform.python_version()}",
     [] if sys.version_info[:2] == (3, 14) else ["Use Python 3.14"])
show(".venv", environment())
if not not_ready:
    show("requirements.txt", pins())
    show("stock_alert.py", program())

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")