# Checks the lookups of part two of lecture six. Run it from inside shop-orders.
# It runs your scripts, types for you, and compares. Screen output is ASCII only.
import platform
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path.cwd() / "scripts"
DATA = Path.cwd() / "data"
LIMIT = 5
not_ready = []


def show(state, name, detail=""):
    print(f"{state:<8} {name:<16}{detail}".rstrip())
    if state != "OK":
        not_ready.append(name)


def run(name, text, timeout=LIMIT):
    """Run one script. Return its lines, or None and the reason it stopped."""
    try:
        done = subprocess.run(
            [sys.executable, str(SCRIPTS / name)],
            input=text,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return None, f"right so far, but too slow. Not finished in {LIMIT} seconds"
    if done.returncode != 0:
        errors = done.stderr.strip().splitlines() or ["no message"]
        return None, ascii(errors[-1])[1:-1]
    return done.stdout.splitlines(), ""


def tidy(line):
    return "".join(line.split())


def check_duplicates():
    if not (SCRIPTS / "duplicates.py").exists():
        show("MISSING", "duplicates.py")
        return
    typed = [str(number) for number in range(1, 60001)] + [""]
    lines, reason = run("duplicates.py", "\n".join(typed) + "\n")
    if lines is None:
        show("WRONG", "duplicates.py")
        print("         Typed    : 60000 order numbers, all different")
        print(f"         Stopped  : {reason}")
        return
    want = ["Unique : 60000", "First repeat : none"]
    last = lines[-2:] if len(lines) >= 2 else [""] * (2 - len(lines)) + lines
    if [tidy(line) for line in last] != [tidy(line) for line in want]:
        show("WRONG", "duplicates.py")
        print("         Typed    : 60000 order numbers, all different")
        print(f"         Expected : {want[-1]}")
        print(f"         Yours    : {ascii(last[-1])[1:-1] or '(nothing)'}")
        return
    show("OK", "duplicates.py")


def check_best():
    if not (SCRIPTS / "best.py").exists():
        show("MISSING", "best.py")
        return
    orders = (DATA / "orders.txt").read_text(encoding="utf-8")
    lines, reason = run("best.py", orders)
    if lines is None:
        show("WRONG", "best.py")
        print("         Typed    : the twelve orders")
        print(f"         Stopped  : {reason}")
        return
    want = ["Products : 5", "Best : Tea 250 g", "Units : 45"]
    last = lines[-3:] if len(lines) >= 3 else [""] * (3 - len(lines)) + lines
    if [tidy(line) for line in last] != [tidy(line) for line in want]:
        show("WRONG", "best.py")
        print("         Typed    : the twelve orders")
        print(f"         Expected : {want[-1]}")
        print(f"         Yours    : {ascii(last[-1])[1:-1] or '(nothing)'}")
        return
    show("OK", "best.py")


if not SCRIPTS.is_dir():
    print("NOT READY: there is no scripts folder here. Check pwd.")
    sys.exit(1)

right_python = sys.version_info[:2] == (3, 14)
show("OK" if right_python else "WRONG", "Python 3.14", platform.python_version())

check_duplicates()
check_best()

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")
