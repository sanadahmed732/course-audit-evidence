# Checks the exercise of part one of lecture eleven. Run it from inside big-day.
# It imports scripts/batches.py, gives in_batches its own items, and counts how many it takes.
# Screen output is ASCII only.
import json
import platform
import subprocess
import sys
from pathlib import Path

SCRIPT = "batches.py"

# This runs in a separate Python, so a mistake in your file cannot stop the checker.
CALLER = '''
import contextlib, io, json, runpy, sys
taken = 0


def source(last):
    """Numbers from 1 to last. It counts how many were taken."""
    global taken
    taken = 0
    for number in range(1, last + 1):
        taken = number
        yield number


def mistake(in_batches):
    """Return the lines that explain the first wrong answer, or an empty list."""
    for last, size, expected in ((7, 3, [[1, 2, 3], [4, 5, 6], [7]]), (6, 3, [[1, 2, 3], [4, 5, 6]]),
                                 (2, 5, [[1, 2]]), (0, 3, [])):
        found = list(in_batches(source(last), size))
        if found != expected:
            lines = [f"Gave     : the numbers 1 to {last}, in batches of {size}" if last else "Gave     : nothing at all",
                     f"Expected : {expected}", f"Found    : {found}"]
            count = sum(len(batch) for batch in found if isinstance(batch, list))
            if len(found) > 1 and all(batch is found[0] for batch in found):
                lines.append("It is the same list every time. Make a new one for each batch")
            elif count < last:
                lines.append(f"{last - count} of {last} never came out. No error, and data is lost")
            return lines
    batches = iter(in_batches(source(100_000), 3))
    first = next(batches)
    if first != [1, 2, 3] or taken > 4:
        return ["Asked for one batch of 3, from 100000 numbers", "Expected : 3 taken", f"Found    : {taken} taken"]
    hints = in_batches.__annotations__
    if len(hints) < 3 or "return" not in hints:
        return ["Type hints are missing", "Expected : one for each input, and one after ->", f"Found    : {len(hints)}"]
    return []


try:
    with contextlib.redirect_stdout(io.StringIO()):
        tool = runpy.run_path(sys.argv[1]).get("in_batches")
        lines = mistake(tool) if callable(tool) else ["There is no function named in_batches"]
except BaseException as error:
    lines = [f"Stopped  : {type(error).__name__}: {error}"]
print(json.dumps(lines))
'''
not_ready = []


def show(state, name, detail="", lines=()):
    print(f"{state:<8} {name:<16}{detail}".rstrip())
    for line in lines:
        print("         " + ascii(line)[1:-1])
    if state != "OK":
        not_ready.append(name)


def first_mistake(path):
    try:
        done = subprocess.run([sys.executable, "-B", "-c", CALLER, str(path)],
                              stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=10)
    except subprocess.TimeoutExpired:
        return ["Stopped  : still running after 10 seconds. Look at the loop"]
    return json.loads(done.stdout.splitlines()[-1])


if not Path("scripts").is_dir():
    print("NOT READY: there is no scripts folder here. Check pwd.")
    sys.exit(1)

right_python = sys.version_info[:2] == (3, 14)
show("OK" if right_python else "WRONG", "Python 3.14", platform.python_version())

path = Path("scripts") / SCRIPT
if not path.exists():
    show("MISSING", SCRIPT)
elif not path.read_bytes().isascii():
    show("WRONG", SCRIPT, lines=["A letter is not ASCII. Keep the script in English"])
else:
    mistake = first_mistake(path)
    show("WRONG" if mistake else "OK", SCRIPT, lines=mistake)

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")