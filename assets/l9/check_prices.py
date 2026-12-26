# Checks the exercise of part one of lecture nine. Run it from inside order-loader.
# It imports scripts/prices.py and calls your two functions with good and bad values.
# Screen output is ASCII only.
import json
import platform
import subprocess
import sys
from pathlib import Path

SCRIPT = "prices.py"

# Each test: the function, its value, then the answer or the error that should come out.
TESTS = [
    ("read_price", "45.5", 45.5),
    ("read_price", "0", "ValueError"),
    ("read_price", "-3", "ValueError"),
    ("read_price", "abc", "ValueError"),
    ("add_prices", ["10", "abc", "5.5", "0"], [15.5, 2]),
    ("add_prices", [], [0, 0]),
    ("add_prices", ["10", None], "TypeError"),
]

# This runs in a separate Python, so a mistake in your file cannot stop the checker.
CALLER = """
import contextlib, importlib.util, io, json, sys
path, tests = sys.argv[1], json.loads(sys.argv[2])
results = []
try:
    with contextlib.redirect_stdout(io.StringIO()):
        spec = importlib.util.spec_from_file_location("exercise", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    problem = ""
except BaseException as error:
    problem = ascii(f"{type(error).__name__}: {error}")[1:-1]
for name, value, expected in tests if not problem else []:
    function = getattr(module, name, None)
    if not callable(function):
        results.append(["missing", ""])
        continue
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            answer = function(value)
        results.append(["returned", ascii(answer), list(answer) if isinstance(answer, tuple) else answer])
    except BaseException as error:
        results.append(["raised", type(error).__name__])
print(json.dumps([problem, results], default=ascii))
"""
not_ready = []


def show(state, name, detail="", lines=()):
    print(f"{state:<8} {name:<16}{detail}".rstrip())
    for line in lines:
        print("         " + line)
    if state != "OK":
        not_ready.append(name)


def same(answer, expected):
    if isinstance(expected, list):
        return isinstance(answer, list) and len(answer) == len(expected) and all(
            same(one, two) for one, two in zip(answer, expected))
    return type(answer) in (int, float) and abs(answer - expected) < 0.005


def first_mistake(path):
    """Return the lines that explain the first wrong answer, or an empty list."""
    try:
        done = subprocess.run(
            [sys.executable, "-B", "-c", CALLER, str(path), json.dumps(TESTS)],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=5)
    except subprocess.TimeoutExpired:
        return ["Stopped  : still running after 5 seconds. Look at the loop"]
    problem, results = json.loads(done.stdout.splitlines()[-1])
    if problem:
        return [f"Stopped  : {problem}"]
    for (name, value, expected), (what, text, *answer) in zip(TESTS, results):
        if what == "missing":
            return [f"Missing  : there is no function named {name}"]
        called = f"Called   : {name}({value!r})"
        if isinstance(expected, str):
            if what == "raised" and text == expected:
                continue
            wanted = f"{expected} comes out"
        else:
            if what == "returned" and same(answer[0], expected):
                continue
            wanted = str(tuple(expected) if isinstance(expected, list) else expected)
        found = f"{text} came out" if what == "raised" else f"returned {text}"
        lines = [called, f"Expected : {wanted}", f"Found    : {found}"]
        if expected == "TypeError" and what == "returned":
            lines.append("None is a bug in the program, not a bad price. You hid it")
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