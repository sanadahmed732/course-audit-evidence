# Checks the exercises of part one of lecture seven. Run it from inside shop-report.
# It imports your files and calls your functions with its own values.
# Screen output is ASCII only.
import json
import platform
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path.cwd() / "scripts"

# For each file: the function, then its calls. Each call has values, names and answer.
TESTS = {
    "discount.py": (
        "after_discount",
        [
            ([200, 10], {}, 180),
            ([49.5, 20], {}, 39.6),
            ([80, 0], {}, 80),
        ],
    ),
    "big_orders.py": (
        "count_big",
        [
            ([[12, 10, 4]], {}, 2),
            ([[12, 10, 4], 12], {}, 1),
            ([[12, 10, 4]], {"limit": 4}, 3),
            ([[]], {}, 0),
        ],
    ),
}

# This runs in a separate Python, so a mistake in your file cannot stop the checker.
CALLER = """
import contextlib, importlib.util, io, json, sys
path, name, calls = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
answers = []
calling = False
try:
    with contextlib.redirect_stdout(io.StringIO()):
        spec = importlib.util.spec_from_file_location("exercise", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    function = getattr(module, name, None)
    calling = True
    for values, names in calls if callable(function) else []:
        screen = io.StringIO()
        with contextlib.redirect_stdout(screen):
            value = function(*values, **names)
        number = value if type(value) in (int, float) else None
        answers.append([number, ascii(value), ascii(screen.getvalue().strip())[1:-1]])
    problem = "" if callable(function) else "missing"
except BaseException as error:
    problem = ascii(f"{type(error).__name__}: {error}")[1:-1]
print(json.dumps([problem, answers, calling]))
"""
not_ready = []


def show(state, name, detail=""):
    print(f"{state:<8} {name:<16}{detail}".rstrip())
    if state != "OK":
        not_ready.append(name)


def written(name, values, names):
    """The call as a learner would type it."""
    parts = [repr(value) for value in values]
    parts += [f"{key}={value!r}" for key, value in names.items()]
    return f"{name}({', '.join(parts)})"


def first_mistake(path, name, tests):
    """Return the lines that explain the first wrong answer, or an empty list."""
    calls = json.dumps([[values, names] for values, names, _ in tests])
    try:
        done = subprocess.run(
            [sys.executable, "-B", "-c", CALLER, str(path), name, calls],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except subprocess.TimeoutExpired:
        return ["Stopped  : still running after 5 seconds. Look at the loop"]
    problem, answers, calling = json.loads(done.stdout.splitlines()[-1])
    if problem == "missing":
        return [f"Missing  : there is no function named {name}"]
    if problem.startswith("EOFError"):
        return ["Stopped  : it asks a question. Take the values from the parameters"]
    for (values, names, expected), (number, value, screen) in zip(tests, answers):
        if number is not None and abs(number - expected) < 0.005:
            continue
        lines = [
            f"Called   : {written(name, values, names)}",
            f"Expected : {expected}",
            f"Returned : {value}",
        ]
        if value == "None" and screen:
            lines.append(f"Printed  : {screen}. Printing is not returning")
        return lines
    if problem and not calling:
        return [f"Stopped  : {problem}"]
    if problem:
        values, names, _ = tests[len(answers)] if len(answers) < len(tests) else tests[0]
        return [f"Called   : {written(name, values, names)}", f"Stopped  : {problem}"]
    return []


if not SCRIPTS.is_dir():
    print("NOT READY: there is no scripts folder here. Check pwd.")
    sys.exit(1)

right_python = sys.version_info[:2] == (3, 14)
show("OK" if right_python else "WRONG", "Python 3.14", platform.python_version())

for file_name, (function_name, tests) in TESTS.items():
    path = SCRIPTS / file_name
    if not path.exists():
        show("MISSING", file_name)
        continue
    if not path.read_bytes().isascii():
        show("WRONG", file_name)
        print("         A letter is not ASCII. Keep the script in English")
        continue
    mistake = first_mistake(path, function_name, tests)
    show("WRONG" if mistake else "OK", file_name)
    for line in mistake:
        print("         " + line)

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")