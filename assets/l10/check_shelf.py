# Checks the exercise of part one of lecture ten. Run it from inside shop-day.
# It imports scripts/shelf.py, makes two shelves of its own, uses them, and compares.
# Screen output is ASCII only.
import json
import platform
import subprocess
import sys
from pathlib import Path

SCRIPT = "shelf.py"

# Two shelves are made first: rice with 10, tea with 4. Then these run one by one.
# Each step: the code, then the answer or the error that should come out.
STEPS = [
    ("rice.product", "Rice 5 kg"),
    ("rice.quantity", 10),
    ("rice.add(5)", None),
    ("rice.quantity", 15),
    ("tea.quantity", 4),
    ("rice.take(3)", None),
    ("rice.quantity", 12),
    ("rice.take(13)", "ValueError"),
    ("rice.quantity", 12),
    ("rice.take(12)", None),
    ("rice.quantity", 0),
    ("rice.moves", [5, -3, -12]),
    ("tea.moves", []),
    ("tea.quantity = 99", "AttributeError"),
    ("tea.quantity", 4),
]
HINTS = {
    "tea.quantity": "Only the rice moved. Does each shelf keep its own quantity?",
    "tea.moves": "Only the rice moved. Does each shelf make its own list?",
    "tea.quantity = 99": "The quantity was changed from outside, and nobody noticed",
}

# This runs in a separate Python, so a mistake in your file cannot stop the checker.
CALLER = """
import contextlib, io, json, runpy, sys
path, steps = sys.argv[1], json.loads(sys.argv[2])
quiet = io.StringIO()
problem, results = "", []
def name_of(error):
    return "AttributeError" if isinstance(error, AttributeError) else type(error).__name__
with contextlib.redirect_stdout(quiet):
    try:
        names = runpy.run_path(path)
        names["rice"] = names["Shelf"]("Rice 5 kg", 10)
        names["tea"] = names["Shelf"]("Tea 250 g", 4)
    except BaseException as error:
        problem = "there is no class named Shelf" if repr(error) == "KeyError('Shelf')" else f"{type(error).__name__}: {error}"
    for code, expected in steps if not problem else []:
        try:
            answer = exec(code, names) if " = " in code else eval(code, names)
            results.append(["returned", ascii(answer), answer])
        except BaseException as error:
            results.append(["raised", name_of(error), ascii(str(error))[1:-1]])
print(json.dumps([ascii(problem)[1:-1], results], default=ascii))
"""
not_ready = []


def show(state, name, detail="", lines=()):
    print(f"{state:<8} {name:<16}{detail}".rstrip())
    for line in lines:
        print("         " + line)
    if state != "OK":
        not_ready.append(name)


def first_mistake(path):
    """Return the lines that explain the first wrong step, or an empty list."""
    try:
        done = subprocess.run(
            [sys.executable, "-B", "-c", CALLER, str(path), json.dumps(STEPS)],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=5)
    except subprocess.TimeoutExpired:
        return ["Stopped  : still running after 5 seconds. Look at the loop"]
    problem, results = json.loads(done.stdout.splitlines()[-1])
    if problem:
        return [f"Stopped  : {problem}"]
    for (code, expected), (what, text, extra) in zip(STEPS, results):
        raises = isinstance(expected, str) and expected.endswith("Error")
        if raises and what == "raised" and text == expected:
            continue
        if not raises and what == "returned" and (extra == expected or expected is None):
            continue
        wanted = f"{expected} comes out" if raises else "no error" if expected is None else repr(expected)
        found = f"{text}: {extra}" if what == "raised" else "no error" if raises else text
        lines = [f"Ran      : {code}", f"Expected : {wanted}", f"Found    : {found}"]
        if what == "returned" and code in HINTS:
            lines.append(HINTS[code])
        return lines
    return []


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