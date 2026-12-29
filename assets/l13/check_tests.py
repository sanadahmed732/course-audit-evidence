# Checks the exercises of lecture thirteen. Run it from inside parcel-tests:
#   python ../check_tests.py --part 1
#   python ../check_tests.py --part 2
# It runs YOUR tests with pytest, many times, and reads what pytest prints:
# on code that follows the rules, on broken copies of it, and on your own code.
# The network is closed while your tests run. Your files are not changed. ASCII only.
import argparse
import importlib.util
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

WEIGHT = '''def to_grams(text):
    parts = text.lower().split()
    if len(parts) != 2 or parts[1] not in ("kg", "g"):
        raise ValueError(f"Not a weight: {text}")
    number = float(parts[0])
    if number <= 0:
        raise ValueError(f"Not a weight: {text}")
    if parts[1] == "kg":
        return round(number * 1000)
    return round(number)
'''
COST = '''from parcel.prices import fetch_price
from parcel.weight import to_grams



def ship_cost(weight, city):
    return round(to_grams(weight) / 1000 * fetch_price(city), 2)
'''
# What goes wrong in the broken copy, the right text, the broken text.
WEIGHT_COPIES = [
    ("2.5 kg gives 2000", "round(number * 1000)", "int(number) * 1000"),
    ("250 g gives 250000", 'parts[1] == "kg"', "True"),
    ("2 KG is refused", "text.lower()", "text"),
    ("-2 kg gives -2000, and no error", "number <= 0", "False"),
    ("3 boxes gives 3, and no error", ' or parts[1] not in ("kg", "g")', ""),
]
COST_COPIES = [
    ("the price from the source is not used", "fetch_price(city)", "(fetch_price(city) * 0 + 37.25)"),
    ("the source is asked about another city", "fetch_price(city)", 'fetch_price("Nowhere")'),
    ("the weight stays in grams", " / 1000", ""),
]
# A small pytest plugin. It closes the network, and names every test that tries to use it.
GUARD = '''import socket
now, tried = [""], []


def closed(*args, **kwargs):
    tried.append(now[0])
    raise OSError("the checker closed the network")


def pytest_configure(config):
    socket.getaddrinfo = closed
    socket.socket.connect = closed



def pytest_runtest_logstart(nodeid, location):
    now[0] = nodeid


def pytest_terminal_summary(terminalreporter):
    for name in dict.fromkeys(tried):
        terminalreporter.write_line(f"NETWORK {name}")
'''
not_ready = []


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        print("         " + ascii(line)[1:-1][:110], flush=True)
    if problems:
        not_ready.append(name)


def run_tests(tests, code=None):
    """Run the learner's tests on one version of the code. Return the lines of the pytest summary."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        folder = Path(folder).resolve()
        project = folder / "project"
        shutil.copytree(".", project, ignore=shutil.ignore_patterns(".venv", ".git", "__pycache__", ".pytest_cache", "*.egg-info"))
        for name, text in (code or {}).items():
            (project / "src" / "parcel" / name).write_text(text, encoding="utf-8")
        (folder / "guard.py").write_text(GUARD, encoding="utf-8")
        settings = {key: value for key, value in os.environ.items() if key != "PYTEST_ADDOPTS"}
        settings |= {"PYTHONPATH": os.pathsep.join([str(project / "src"), str(folder)]), "PYTHONDONTWRITEBYTECODE": "1",
                     "PYTHONIOENCODING": "utf-8", "COLUMNS": "300"}
        try:

            done = subprocess.run([sys.executable, "-m", "pytest", *tests, "-q", "-rA", "--tb=no", "--color=no",
                                   "-p", "no:cacheprovider", "-p", "guard"], cwd=project, env=settings,
                                  stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", errors="replace", timeout=60)
        except subprocess.TimeoutExpired:
            return ["ERROR your tests are still running after 60 seconds"]
    lines = [line for line in done.stdout.splitlines() if re.match(r"(PASSED|FAILED|ERROR|NETWORK) ", line)]
    if done.returncode not in (0, 1) and not any(line.startswith("ERROR") for line in lines):
        last = (done.stdout + done.stderr).strip().splitlines() or ["pytest printed nothing"]
        return [f"ERROR {last[-1]}"]
    return lines


def bad(lines):
    return [line for line in lines if line.startswith(("FAILED", "ERROR"))]


def rows(lines):
    """How many rows every parametrized test has."""
    names = [line.split(" ", 1)[1].split("[")[0] for line in lines if "[" in line and not line.startswith("NETWORK")]
    return sorted(Counter(names).values(), reverse=True)


def broken(tests, right, name, copies):
    """Every broken copy must turn at least one test red."""
    for what, old, new in copies:
        if not bad(run_tests(tests, right | {name: right[name].replace(old, new)})):
            return ["Your tests stay green on a broken copy of the code", f"There, {what}"]
    return []


reader = argparse.ArgumentParser(prog="check_tests.py", description="Check the exercises of lecture thirteen")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")

part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("src/parcel").is_dir():
    print("NOT READY: this is not parcel-tests. Check pwd.")
    sys.exit(1)
if not importlib.util.find_spec("pytest"):
    print("NOT READY: pytest is not installed here. Is (.venv) on?")
    sys.exit(1)

show(f"Python 3.14      {platform.python_version()}",
     [] if sys.version_info[:2] == (3, 14) else ["Use Python 3.14"])

wanted = ["tests/test_weight.py", "tests/test_cost.py"][:part]
missing = [name for name in wanted if not Path(name).exists()]
if missing:
    show("your tests", [f"There is no {missing[0]} here"])
else:
    right = {"weight.py": WEIGHT, "cost.py": COST}
    lines = run_tests(wanted, right)
    touched = [line.split(" ", 1)[1] for line in lines if line.startswith("NETWORK")]
    if part == 2 or touched:
        show("off the network", [f"Tried to go out : {touched[0]}", "Which name does the code call? Patch that one"] if touched else [])
    if not touched:
        problems = bad(lines)
        why = "The code here follows the rules, so look at the test"
        if any(line.startswith("ERROR") for line in problems):
            why = "The tests did not start. Run python -m pytest, and read the E lines"
        show("your tests", [problems[0], why] if problems else [])
        if not problems:
            found = rows(lines)
            if part == 1:
                show("rows", [] if len(found) > 1 and found[0] >= 4 and found[1] >= 3 else

                     ["Expected : two parametrized tests, one with 4 rows, one with 3",
                      f"Found    : {', '.join(map(str, found)) or 'no parametrized test'}"])
            show("broken copies", broken(wanted[:1], right, "weight.py", WEIGHT_COPIES)
                 or (broken(wanted[1:], right, "cost.py", COST_COPIES) if part == 2 else []))
            problems = bad(run_tests(wanted))
            show("your code", [problems[0], "Your test agrees with the rules, so look at the code"] if problems else [])

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")