# Checks the last exercise of lecture eleven. Run it from inside big-day.
# It copies your program to a new project with its own files, and counts every line
# that your generator reads from them. It also makes the body of your with block fail.
# Screen output is ASCII only.
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKIP = shutil.ignore_patterns("data", "out", "scripts", "__pycache__", ".git")
ROWS = 50_000
HEADER = "order,product,quantity\n"
SMALL = HEADER + '71,"Cheese, white",3\n72,\u0623\u0631\u0632,20\n73,Oil 1 L,25\n'

# This runs in a separate Python, in the new project.
PROBE = r'''
import builtins, contextlib, inspect, io, json, sys
from pathlib import Path
sys.path.insert(0, ".")
ROWS = int(sys.argv[1])
report = {}
opened = []
real_open = io.open


class Counted(io.TextIOWrapper):
    """A real text file that counts the lines taken from it."""
    lines = 0

    def readline(self, *size):
        line = super().readline(*size)
        self.lines += bool(line)
        return line

    def read(self, *size):
        text = super().read(*size)
        self.lines += text.count("\n")
        return text


def counted_open(file, mode="r", buffering=-1, encoding=None, errors=None, newline=None, *more):
    if mode not in ("r", "rt") or not str(file).endswith(".csv"):
        return real_open(file, mode, buffering, encoding, errors, newline, *more)
    opened.append(Counted(real_open(file, "rb"), encoding=encoding, errors=errors, newline=newline))
    return opened[-1]


io.open = builtins.open = counted_open


class Wrong(Exception):
    pass


def need(good, *lines):
    if not good:
        raise Wrong(*lines)


def check(name, function):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            function()
        report[name] = []
    except Wrong as error:
        report[name] = list(error.args)
    except BaseException as error:
        report[name] = [f"Stopped  : {type(error).__name__}: {error}"]


def rows():
    expected = [["71", "Cheese, white", "3"], ["72", chr(1571) + chr(1585) + chr(1586), "20"], ["73", "Oil 1 L", "25"]]
    found = [list(dict(row).values()) for row in stream.read_rows("data/small.csv")]
    need(found == expected, f"Expected : {expected}", f"Found    : {found}")


def one_by_one():
    opened.clear()
    rows = iter(stream.read_rows("data/large.csv"))
    for number in range(3):
        next(rows)
    need(opened, "read_rows did not open the file with open")
    need(opened[-1].lines <= 10, f"Asked for 3 rows, from a file of {ROWS + 1} lines",
         "Expected : a few lines read", f"Found    : {opened[-1].lines} lines read")


def closing():
    opened.clear()
    count = 0
    for row in stream.read_rows("data/large.csv"):
        count += 1
    need(count == ROWS, "Looped over the large file", f"Expected : {ROWS} rows", f"Found    : {count} rows")
    need(opened and opened[-1].closed, "The loop ended, and the file is still open")


def old_report():
    path = Path("out/report.csv")
    path.write_text("old\n", encoding="utf-8")
    return path


def safe_report():
    path = old_report()
    with stream.open_report(str(path)) as file:
        file.write("new " + chr(1571) + "\n")
        need(path.read_text(encoding="utf-8") == "old\n", "The real report changed before the body ended")
    need(file.closed, "The body ended, and the file is still open")
    found = path.read_text(encoding="utf-8", errors="replace").strip()
    need(found == "new " + chr(1571), "The new report is not under the real name", f"Found    : {found}")
    need(not Path("out/report.csv.part").exists(), "report.csv.part is still there")


def failure():
    path = old_report()
    kept = None
    try:
        with stream.open_report(str(path)) as file:
            kept = file
            file.write("half\n")
            raise ValueError("made by the checker")
    except ValueError:
        pass
    else:
        raise Wrong("The body failed, and the error was hidden", "Expected : ValueError comes out")
    need(kept.closed, "The body failed, and the file is still open")
    need(path.read_text(encoding="utf-8") == "old\n", "The body failed, and the old report is gone")


def hints():
    for name in ("read_rows", "open_report"):
        tool = inspect.unwrap(getattr(stream, name))
        found = tool.__init__.__annotations__ if isinstance(tool, type) else tool.__annotations__
        need("return" in found and len(found) >= 2, f"{name} needs a type hint for path, and one after ->")


try:
    with contextlib.redirect_stdout(io.StringIO()):
        import stream
    for name in ("read_rows", "open_report"):
        need(callable(getattr(stream, name, None)), f"There is no {name}")
except Wrong as error:
    report["stream.py"] = list(error.args)
except BaseException as error:
    report["stream.py"] = [f"Stopped  : {type(error).__name__}: {error}"]
else:
    check("the rows", rows)
    check("one by one", one_by_one)
    check("the closing", closing)
    check("the report", safe_report)
    check("a failure", failure)
    check("type hints", hints)
print(json.dumps(report, default=str))
'''
not_ready = []


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}")
    for line in problems:
        print("         " + ascii(line)[1:-1])
    if problems:
        not_ready.append(name)


def python(project, *what):
    try:
        done = subprocess.run([sys.executable, "-B", *what], cwd=project, env=os.environ | {"PYTHONIOENCODING": "utf-8"},
                              encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
        return done.returncode, done.stdout, done.stderr
    except subprocess.TimeoutExpired:
        return None, "", "still running after 30 seconds"


def last(text):
    return (text.strip().splitlines() or ["(nothing)"])[-1]


for name in ("stream.py", "run_day.py"):
    if not Path(name).exists():
        print(f"NOT READY: {name} is not here. Check pwd.")
        sys.exit(1)

show(f"Python 3.14     {platform.python_version()}",
     [] if sys.version_info[:2] == (3, 14) else ["Use Python 3.14"])

with tempfile.TemporaryDirectory() as folder:
    project = Path(folder) / "project"
    shutil.copytree(".", project, ignore=SKIP)
    (project / "data").mkdir()
    (project / "out").mkdir()
    (project / "data/small.csv").write_text(SMALL, encoding="utf-8", newline="\n")
    (project / "data/big_orders.csv").write_text(SMALL, encoding="utf-8", newline="\n")
    with (project / "data/large.csv").open("w", encoding="utf-8", newline="\n") as file:
        file.write(HEADER)
        file.writelines(f"{order},Rice 5 kg,1\n" for order in range(1, ROWS + 1))

    code, screen, errors = python(project, "-c", PROBE, str(ROWS))
    report = json.loads(last(screen)) if code == 0 else {"stream.py": [f"Stopped  : {last(errors)}"]}
    for name, problems in report.items():
        show(name, problems)

    if "stream.py" not in report:
        code, screen, errors = python(project, "run_day.py")
        found = last(screen) if code == 0 else last(errors)
        show("run_day.py", [] if found == "Read 3, big 2" else ["Expected : Read 3, big 2", f"Found    : {found}"])

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")