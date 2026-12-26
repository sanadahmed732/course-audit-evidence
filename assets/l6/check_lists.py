# Checks the exercises of part one of lecture six. Run it from inside shop-orders.
# It runs your scripts, types for you, and compares. Screen output is ASCII only.
import platform
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path.cwd() / "scripts"

# For each script: what gets typed, then the lines that must come out last.
TESTS = {
    "find.py": [
        (
            ["Tea 250 g", "Rice 5 kg", "Tea 250 g", "Oil 1 L", "Tea 250 g", ""],
            ["Times : 2", "First : 2"],
        ),
        (["Oil 1 L", "Oil 1 L", "Rice 5 kg", ""], ["Times : 1", "First : 1"]),
        (["Milk 1 L", "Rice 5 kg", "Oil 1 L", ""], ["Times : 0", "First : none"]),
    ],
    "big_list.py": [
        (["4", "12", "10", "9", ""], ["Big : [12, 10]", "Last three : [12, 10, 9]"]),
        (["10", "3", "25", "7", "11", ""], ["Big : [10, 25, 11]", "Last three : [25, 7, 11]"]),
        (["6", ""], ["Big : []", "Last three : [6]"]),
        ([""], ["Big : []", "Last three : []"]),
    ],
}
not_ready = []


def show(state, name, detail=""):
    print(f"{state:<8} {name:<16}{detail}".rstrip())
    if state != "OK":
        not_ready.append(name)


def run(path, typed):
    """Run one script. Return its lines, or None and the reason it stopped."""
    try:
        done = subprocess.run(
            [sys.executable, str(path)],
            input="\n".join(typed) + "\n",
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
        )
    except subprocess.TimeoutExpired:
        return None, "still running after 5 seconds. Look at the loop"
    if done.returncode != 0:
        errors = done.stderr.strip().splitlines() or ["no message"]
        return None, ascii(errors[-1])[1:-1]
    return done.stdout.splitlines(), ""


def tidy(line):
    """Spaces do not matter, so compare without them."""
    return "".join(line.split())


def first_mistake(path, tests):
    """Return the lines that explain the first wrong answer, or an empty list."""
    for typed, expected in tests:
        keys = ", ".join(text or "(empty line)" for text in typed)
        lines, reason = run(path, typed)
        if lines is None:
            return [f"Typed    : {keys}", f"Stopped  : {reason}"]
        last = lines[-len(expected):]
        last = [""] * (len(expected) - len(last)) + last
        for want, got in zip(expected, last):
            if not tidy(got).endswith(tidy(want)):
                label = want.split(":")[0].strip()
                start = max(got.rfind(label), 0)
                yours = ascii(got[start:])[1:-1] or "(nothing)"
                return [f"Typed    : {keys}", f"Expected : {want}", f"Yours    : {yours}"]
    return []


if not SCRIPTS.is_dir():
    print("NOT READY: there is no scripts folder here. Check pwd.")
    sys.exit(1)

right_python = sys.version_info[:2] == (3, 14)
show("OK" if right_python else "WRONG", "Python 3.14", platform.python_version())

for name, tests in TESTS.items():
    path = SCRIPTS / name
    if not path.exists():
        show("MISSING", name)
        continue
    if not path.read_bytes().isascii():
        show("WRONG", name)
        print("         A letter is not ASCII. Keep the script in English")
        continue
    mistake = first_mistake(path, tests)
    show("WRONG" if mistake else "OK", name)
    for line in mistake:
        print("         " + line)

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")