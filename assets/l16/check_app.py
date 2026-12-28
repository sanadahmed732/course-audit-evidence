# Checks the project of lecture sixteen. Run it from inside day-report, with (.venv) on:
#   python ../check_app.py --part 1
#   python ../check_app.py --part 2
# It runs YOUR finished tool with files of its own, which you have not seen, and reads its output.
# Part 2 does what a stranger does: it clones your repository into an empty place, follows
# your README.md there, command by command, and uses the tool. That needs the internet.
# Your files are not changed. Screen output is ASCII only.
import argparse
import csv
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

WINDOWS = os.name == "nt"
BIN = "Scripts" if WINDOWS else "bin"
ORDERS = """order,city,product,quantity,price
1,North one,Rice,2,10.25
2,North two,Tea,1,"1,200"
3,North one,Oil,0,40
4,North nine,Soap,3,5
5,North two,Salt,20,1
6,North six,TV,1,free
7,North one,Sugar,4,2.5
"""
BAD = "order,city,product,quantity,price\n1,North one,Rice,0,10\n"
CITIES = "city,region\nNorth one,East\nNorth two,West\nNorth six,South\n"
SETTINGS = 'cities_file = "north_cities.csv"\nreport_file = "{0}/{0}.csv"\nlog_file = "{0}.log"\nmax_quantity = {1}\n'
REPORT = [("East", 2, 30.5), ("No region", 1, 15), ("West", 2, 1220)]
SMALL_REPORT = [("East", 2, 30.5), ("No region", 1, 15), ("West", 1, 1200)]
# The number of the lecture that a file can come from.
FROM = {"settings.py": {7, 8, 9, 10}, "orders.py": {7, 8, 9, 10, 11}, "batches.py": {11}, "save.py": {8, 11},
        "report.py": {7, 14, 15}, "cli.py": {9, 12}}
RIGHT = '''import pandas as pd


def by_region(rows, cities):
    table = pd.DataFrame(rows, columns=["order", "city", "amount"])
    table = table.merge(cities, on="city", how="left", validate="many_to_one")
    table["region"] = table["region"].fillna("No region")
    groups = table.groupby("region", as_index=False)
    return groups.agg(orders=("order", "count"), total=("amount", "sum"))


def pick_region(table, name):
    if name not in table["region"].tolist():
        raise ValueError(f"Unknown region: {name}")
    return table[table["region"] == name]
'''
# What goes wrong in the broken copy, the right text, the broken text.
COPIES = [
    ("an order from a city with no region falls out", 'how="left"', 'how="inner"'),
    ("total is the average, not the sum", '("amount", "sum")', '("amount", "mean")'),
    ("orders is always one too many", 'return groups.agg(orders=("order", "count"), total=("amount", "sum"))',
     'return groups.agg(orders=("order", "count"), total=("amount", "sum")).eval("orders = orders + 1")'),
    ("pick_region gives every region", 'return table[table["region"] == name]', "return table"),
    ("pick_region says nothing about an unknown region", 'raise ValueError(f"Unknown region: {name}")', "pass"),
]
not_ready = []


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        print("         " + ascii(line)[1:-1][:110], flush=True)
    if problems:
        not_ready.append(name)


def finish():
    if not_ready:
        print("NOT READY: " + ", ".join(not_ready))
        sys.exit(1)
    print("READY")
    sys.exit()


def clean_settings():
    """The settings of this window, without any virtual environment in them.
    PIP_REQUIRE_VIRTUALENV: pip refuses to install into the Python of your computer."""
    skip = ("PYTHONPATH", "PYTHONHOME", "__PYVENV_LAUNCHER__", "PYTEST_ADDOPTS")
    settings = {key: value for key, value in os.environ.items() if key not in skip}
    active = settings.pop("VIRTUAL_ENV", None)
    if active:
        inside = os.path.normcase(os.path.join(active, BIN))
        folders = settings["PATH"].split(os.pathsep)
        settings["PATH"] = os.pathsep.join(one for one in folders if os.path.normcase(one) != inside)
    return settings | {"PIP_REQUIRE_VIRTUALENV": "1", "PIP_DISABLE_PIP_VERSION_CHECK": "1", "PYTHONIOENCODING": "utf-8"}


def find_bash():
    """Git Bash, and never the bash.exe of Windows itself."""
    for path in (os.environ.get("SHELL", ""), shutil.which("bash") or ""):
        for name in (path, path + ".exe"):
            if name.lower().endswith(("bash", "bash.exe")) and Path(name).is_file() and "system32" not in name.lower():
                return name
    print("NOT READY: run this from Git Bash.")
    sys.exit(1)


def run(command, folder, limit=60):
    try:
        done = subprocess.run(command, cwd=folder, env=clean_settings(), stdin=subprocess.DEVNULL,
                              capture_output=True, encoding="utf-8", errors="replace", timeout=limit)
        return done.returncode, done.stdout, done.stderr
    except subprocess.TimeoutExpired:
        return None, "", f"still running after {limit} seconds"


def last(*texts):
    lines = [line for text in texts for line in text.strip().splitlines()]
    return lines[-1] if lines else "(nothing)"


def number(text):
    try:
        return float(text)
    except ValueError:
        return text


def compare(path, expected):
    """The first thing in the report file that is not as expected."""
    if not path.exists():
        return [f"There is no report file {path.parent.name}/{path.name}"]
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))
    if not rows or rows[0] != ["region", "orders", "total"]:
        return ["Expected columns : region, orders, total", f"Found columns    : {', '.join(rows[0]) if rows else '(nothing)'}"]
    for right in expected:
        found = next((row for row in rows[1:] if row[0] == right[0]), None)
        wanted = [str(right[0]), f"{right[1]:g}", f"{right[2]:g}"]
        if not found or number(found[1]) != right[1] or abs(number(found[2]) - right[2]) > 0.001:
            return [f"Expected : {', '.join(wanted)}", f"Found    : {', '.join(found) if found else 'no row for ' + right[0]}"]
    if len(rows) - 1 != len(expected):
        return [f"Expected : {len(expected)} rows", f"Found    : {len(rows) - 1} rows"]
    return []


def one_line(command, words, folder, line):
    """The tool must stop with exit code 1 and one clear line."""
    code, screen, errors = run([command, *words], folder)
    if code == 1 and (screen + errors).strip() == line:
        return []
    return [f"Ran      : day-report {' '.join(words)}", f"Expected : {line}, and exit code 1",
            f"Found    : {last(screen, errors)}, and exit code {code}"]


def counts(screen, kept, rejected):
    found = [re.findall(rf"^{name}\s*:\s*(\d+)\s*$", screen, re.MULTILINE) for name in ("Kept", "Rejected")]
    if found == [[str(kept)], [str(rejected)]]:
        return []
    return [f"Expected : Kept : {kept}, Rejected : {rejected}", f"Found    : {last(screen)}"]


def use_tool(command, part):
    """Use the installed command in an empty folder, with files that you have not seen."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as place:
        folder = Path(place).resolve()
        for name, text in (("north.csv", ORDERS), ("bad.csv", BAD), ("north_cities.csv", CITIES),
                           ("config.toml", SETTINGS.format("day", 100)), ("small.toml", SETTINGS.format("small", 10))):
            (folder / name).write_text(text, encoding="utf-8", newline="\n")
        code, screen, errors = run([command, "north.csv"], folder)
        if code != 0:
            show("the report", ["Ran      : day-report north.csv", f"Stopped  : {last(screen, errors)}"])
            return
        show("the report", compare(folder / "day" / "day.csv", REPORT))
        show("the screen", counts(screen, 5, 2))
        path = folder / "day.log"
        lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
        ends = [place for place, line in enumerate(lines) if " INFO Kept " in line]
        problems = [] if lines and lines[-1].endswith("INFO Kept 5, rejected 2") else ["Expected last line : INFO Kept 5, rejected 2"]
        if problems and ends:
            after = len(lines) - 1 - ends[-1]
            problems += [f"Found              : {lines[ends[-1]].partition(' INFO ')[2]}, and {after} lines after it"]
        elif problems:
            problems += [f"Found last line    : {last(*lines[-1:])}"]
        if not problems and sum(" WARNING " in line for line in lines) != 2:
            problems = ["Expected : one WARNING for each rejected order"]
        show("the log", problems)
        code, screen, errors = run([command, "north.csv", "--config", "small.toml"], folder)
        show("--config", [f"Ran      : day-report north.csv --config small.toml", f"Stopped  : {last(screen, errors)}"] if code != 0
             else compare(folder / "small" / "small.csv", SMALL_REPORT))
        show("a missing file", one_line(command, ["nothing.csv"], folder, "No file: nothing.csv")
             or one_line(command, ["north.csv", "--config", "nothing.toml"], folder, "No file: nothing.toml"))
        code, screen, errors = run([command, "bad.csv"], folder)
        show("a day with no good order", [f"Stopped  : {last(screen, errors)}"] if code != 0 else counts(screen, 0, 1))
        if part == 2:
            run([command, "north.csv"], folder)
            before = (folder / "day" / "day.csv").read_bytes()
            problems = one_line(command, ["north.csv", "--region", "Moon"], folder, "Unknown region: Moon")
            if not problems and (folder / "day" / "day.csv").read_bytes() != before:
                problems = ["The report file changed, and the region is unknown"]
            if not problems:
                code, screen, errors = run([command, "north.csv", "--region", "West"], folder)
                problems = [f"Stopped  : {last(screen, errors)}"] if code != 0 else compare(folder / "day" / "day.csv", REPORT[2:])
                if not problems and ("East" in screen or "West" not in screen):
                    problems = ["The screen does not show West alone"]
            show("--region", problems)


def saved():
    """Everything is committed, on main, and nothing that Git should leave out is in it."""
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    if run(["git", "branch", "--show-current"], ".")[1].strip() != "main":
        return [f"Expected : the branch main", f"Found    : {last(run(['git', 'branch', '--show-current'], '.')[1])}"]
    changed = run(["git", "status", "--porcelain", "--untracked-files=all"], ".")[1].splitlines()
    if changed:
        return ["Not committed : " + ", ".join(line[3:].strip('"') for line in changed), "Who clones it will not find this"]
    inside = [name for name in run(["git", "ls-files"], ".")[1].splitlines() if re.search(r"(^|/)(\.venv|__pycache__|\.env)(/|$)|\.log$", name)]
    return [f"Git keeps {inside[0]}. It belongs in .gitignore"] if inside else []


def section(text, title):
    """The lines under one heading of README.md, or None."""
    found = re.search(rf"^##\s+{re.escape(title)}\s*$(.*?)(?=^##?\s|\Z)", text, re.MULTILINE | re.DOTALL | re.IGNORECASE)
    return found[1].strip() if found else None


def parts(text):
    """One line for each file, with a lecture that really built it."""
    under = section(text, "Parts")
    if under is None:
        return ["There is no heading ## Parts"]
    for path in sorted(Path("src/day_report").glob("*.py")):
        if path.name == "__init__.py":
            continue
        line = next((one for one in under.splitlines() if re.search(rf"\b{re.escape(path.name)}", one)), None)
        numbers = {int(one) for one in re.findall(r"\d+", line.replace(path.name, ""))} if line else set()
        if not numbers:
            return [f"{path.name} has no lecture number beside it"]
        if not numbers & FROM.get(path.name, set(range(4, 16))):
            return [f"Found : {line.strip()}", "Open the file. Which lecture taught what is in it?"]
    return []


def doubled(text):
    under = section(text, "If the data doubled")
    if under is None:
        return ["There is no heading ## If the data doubled"]
    names = [path.name for path in Path("src/day_report").glob("*.py")]
    if not any(name in under for name in names):
        return ["Name the file you would change first, such as cli.py"]
    return [] if len(under.split()) >= 6 else ["Say why, in one sentence"]


def readme_commands(text):
    """Every command in the code blocks of README.md, in order."""
    commands = []
    for block in re.findall(r"^```[a-z]*\n(.*?)^```", text, re.DOTALL | re.MULTILINE):
        for line in block.splitlines():
            line = line.strip().removeprefix("$ ")
            if line and not line.startswith("#"):
                commands.append(line)
    return commands


def follow(commands, project):
    """Run them in one Git Bash. Return the lines that explain the first one that fails."""
    script = "".join(f"echo '@@{place}' >&2\n{command}\n[ $? -eq 0 ] || exit 90\n"
                     for place, command in enumerate(commands))
    if not WINDOWS:
        script = script.replace("/Scripts/", "/bin/")
    (project.parent / "steps.sh").write_text(script, encoding="utf-8", newline="\n")
    code, screen, errors = run([find_bash(), "../steps.sh"], project, 900)
    if code == 0:
        return []
    place, _, after = errors.rpartition("@@")[2].partition("\n")
    command = commands[int(place)] if place.isdigit() else "?"
    return ["A stranger stops here", f"Ran      : {command}", f"Found    : {last(screen if not after.strip() else '', after)}"]


def tests(python, project):
    """The learner's tests on code that follows the rules, and on broken copies of it."""
    if not (project / "tests" / "test_report.py").exists():
        return ["There is no tests/test_report.py"]
    path = project / "src" / "day_report" / "report.py"
    command = [python, "-m", "pytest", "tests/test_report.py", "-q", "--tb=line", "--color=no", "-p", "no:cacheprovider"]
    path.write_text(RIGHT, encoding="utf-8")
    code, screen, errors = run(command, project)
    if code != 0:
        return ["Red on code that follows the rules", last(screen, errors)]
    for what, old, new in COPIES:
        path.write_text(RIGHT.replace(old, new), encoding="utf-8")
        if run(command, project)[0] == 0:
            return ["Your tests stay green on a broken copy of report.py", f"There, {what}"]
    return []


reader = argparse.ArgumentParser(prog="check_app.py", description="Check the project of lecture sixteen")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("src/day_report").is_dir():
    print("NOT READY: this is not day-report, or src/day_report is not here. Check pwd.")
    sys.exit(1)
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
show(f"Python 3.14      {platform.python_version()}",
     [] if sys.version_info[:2] == (3, 14) else ["Use Python 3.14"])

if part == 1:
    command = shutil.which("day-report", path=str(Path(sys.executable).parent))
    show("day-report", [] if command else ["The command is not installed here. Is (.venv) on? Then python -m pip install -e ."])
    if command:
        use_tool(command, 1)
    finish()

show("Git", saved())
text = Path("README.md").read_text(encoding="utf-8", errors="replace") if Path("README.md").exists() else ""
commands = readme_commands(text)
show("README.md: commands", [] if any(line.startswith("day-report ") for line in commands) and any("pytest" in line for line in commands)
     else ["Expected : a code block that installs, runs day-report, and runs pytest"])
show("README.md: Parts", parts(text))
show("README.md: If the data doubled", doubled(text))
if not_ready:
    finish()
print("Wait     A clone of your repository, and your README.md, line by line", flush=True)
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as place:
    project = Path(place).resolve() / "stranger"
    code, screen, errors = run(["git", "clone", "--quiet", str(Path.cwd()), str(project)], place, 120)
    problems = [last(screen, errors)] if code != 0 else follow(commands, project)
    show("a stranger follows it", problems)
    made = next((path.parent for path in project.glob("*/pyvenv.cfg")), None)
    command = shutil.which("day-report", path=str(made / BIN)) if made else None
    if not problems and not command:
        show("day-report", ["README.md does not make an environment with the command in it"])
    if not problems and command:
        use_tool(command, 2)
        show("your tests", tests(shutil.which("python", path=str(made / BIN)), project))
finish()