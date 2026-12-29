# Checks the last exercise of lecture seven. Run it from inside old-report.
# It runs old_report.py and your main.py on the same days and compares every line.
# Then it looks at the job of each file. Screen output is ASCII only.
import ast
import hashlib
import platform
import re
import subprocess
import sys
from pathlib import Path

HERE = Path.cwd()
PACKAGE = HERE / "report"
OLD_FILE = "d087d71f8f723beb011379391082311415ec4579813d9c0890c59e429f4b1660"
VAGUE = {
    "code", "common", "file", "files", "function", "functions", "helper", "helpers",
    "misc", "module", "modules", "my", "new", "old", "other", "part", "program", "script",
    "stuff", "temp", "test", "things", "tool", "tools", "util", "utils", "work",
}
DAYS = {
    "one order of 100 units": ["Rice 5 kg,100"],
    "one order of 99 units": ["Oil 1 L,99"],
    "three products": ["Tea 250 g,9", "Oil 1 L,7", "Tea 250 g,14", "Rice 5 kg,20"],
    "an empty day": [],
}
not_ready = []


def show(state, name, *lines):
    print(f"{state:<8} {name}")
    for line in lines:
        print("         " + line)
    if state != "OK":
        not_ready.append(name)


def python(*words, typed=()):
    """Run Python here. Return its lines, or None and the reason it stopped."""
    try:
        done = subprocess.run(
            [sys.executable, "-B", *words],
            input="\n".join([*typed, ""]) + "\n",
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


def is_main_test(node):
    """True for: if __name__ == "__main__":"""
    return isinstance(node, ast.If) and "__name__" in ast.unparse(node.test)


def look(path):
    """Return the called names, what the file makes, and the imported names."""
    body = ast.parse(path.read_bytes(), filename=str(path)).body
    nodes = [node for part in body if not is_main_test(part) for node in ast.walk(part)]
    calls = {node.func.id for node in nodes
             if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}
    makes = [node for node in nodes if isinstance(node, (ast.FunctionDef, ast.Assign))]
    imports = {node.module or "" for node in nodes if isinstance(node, ast.ImportFrom)}
    imports |= {name.name for node in nodes if isinstance(node, ast.Import)
                for name in node.names}
    return calls, makes, imports


def clear_name(name):
    words = [word for word in re.split(r"[_0-9]+", name) if word]
    return bool(re.fullmatch(r"[a-z][a-z0-9_]{2,}", name)) and not set(words) <= VAGUE


def first_difference():
    """Return the lines that explain the first different line, or an empty list."""
    for name, orders in DAYS.items():
        old, _ = python("old_report.py", typed=orders)
        new, reason = python("main.py", typed=orders)
        if new is None:
            return [f"Typed    : {name}", f"Stopped  : {reason}"]
        for number in range(max(len(old), len(new))):
            was = old[number] if number < len(old) else "(no line)"
            now = new[number] if number < len(new) else "(no line)"
            if was != now:
                return [
                    f"Typed    : {name}",
                    f"Old      : {was}",
                    f"New      : {ascii(now)[1:-1]}",
                ]
    return []


if not (HERE / "old_report.py").exists():
    print("NOT READY: old_report.py is not here. Check pwd.")
    sys.exit(1)

right_python = sys.version_info[:2] == (3, 14)
show("OK" if right_python else "WRONG", f"Python 3.14     {platform.python_version()}")

text = (HERE / "old_report.py").read_bytes().replace(b"\r\n", b"\n")
if hashlib.sha256(text).hexdigest() != OLD_FILE:
    show("WRONG", "old_report.py", "It was changed. Keep the old program as it was")

wanted = [HERE / "main.py", PACKAGE / "__init__.py"]
missing = [path for path in wanted if not path.exists()]
for path in missing:
    show("MISSING", path.relative_to(HERE).as_posix())
modules = sorted(path for path in PACKAGE.glob("*.py") if path.stem != "__init__")
if len(modules) < 3:
    show("MISSING", "modules in report", f"Found {len(modules)}. The program has three jobs")

if missing or not modules:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)

try:
    jobs = {path: look(path) for path in modules}
    main_calls, _, main_imports = look(HERE / "main.py")
except SyntaxError as error:
    show("WRONG", Path(error.filename or "a file").name, f"SyntaxError in line {error.lineno}")
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)

readers = printers = workers = 0
for path, (calls, makes, _) in jobs.items():
    problems = []
    if not clear_name(path.stem):
        problems.append("The name does not say its job")
    if not path.read_bytes().isascii():
        problems.append("A letter is not ASCII. Keep the file in English")
    if not makes:
        problems.append("It makes nothing for the others to import")
    if {"input", "print"} <= calls:
        problems.append("It reads and it prints. Those are two jobs")
    noise, reason = python("-c", f"import report.{path.stem}")
    if noise is None:
        problems.append(f"Importing it stopped: {reason}")
    elif noise:
        problems.append("Importing it prints. Move that line under the main test")
    readers += "input" in calls
    printers += "print" in calls
    workers += not {"input", "print"} & calls and bool(makes)
    show("WRONG" if problems else "OK", path.name, *problems)

if not (readers and printers and workers):
    show("WRONG", "three jobs", "One file reads, one calculates, one prints")

problems = []
if {"input", "print"} & main_calls:
    problems.append("It reads or prints by itself. It should only call the modules")
if any("old_report" in name for name in main_imports):
    problems.append("It uses the old program. Use your modules")
show("WRONG" if problems else "OK", "main.py", *problems)

difference = first_difference()
show("WRONG" if difference else "OK", "same output", *difference)

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")