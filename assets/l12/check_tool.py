# Checks the last exercise of lecture twelve. Run it from inside stock-alert.
# It copies the project to an empty place, without your .venv. There it runs the commands
# of your README.md, one by one, as a stranger would. Then it uses the tool with its own file.
# It needs the internet. Screen output is ASCII only.
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

WINDOWS = os.name == "nt"
BIN = "Scripts" if WINDOWS else "bin"
PIN = re.compile(r"[A-Za-z0-9._-]+==[^=<>~!*,;\s]+")
SKIP = shutil.ignore_patterns(".venv", "venv", "env", "fresh", "*.egg-info", "build", "dist", "__pycache__", ".git")
STOCK = "product,units\nNorth rice,3\nNorth tea,7\nNorth oil,8\nNorth sugar,12\n"
not_ready = []


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        print("         " + ascii(line)[1:-1], flush=True)
    if problems:
        not_ready.append(name)


def clean_settings():
    """The settings of this window, without any virtual environment in them.

    PIP_REQUIRE_VIRTUALENV: pip refuses to install into the Python of your computer."""
    settings = {key: value for key, value in os.environ.items() if key not in ("PYTHONPATH", "PYTHONHOME", "__PYVENV_LAUNCHER__")}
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



def readme_commands():
    """Every command in the code blocks of README.md, in order."""
    text = Path("README.md").read_text(encoding="utf-8", errors="replace")
    commands = []
    for block in re.findall(r"^```[a-z]*\n(.*?)^```", text, re.DOTALL | re.MULTILINE):
        for line in block.splitlines():
            line = line.strip().removeprefix("$ ")
            if line and not line.startswith("#"):
                commands.append(line)
    return commands


def follow(commands, project):
    """Run them in one Git Bash. Return the lines that explain the first one that fails."""
    script = "".join(f"echo '@@{number}' >&2\n{command}\n[ $? -eq 0 ] || exit 90\n"
                     for number, command in enumerate(commands))
    if not WINDOWS:
        script = script.replace("/Scripts/", "/bin/")
    (project.parent / "steps.sh").write_text(script, encoding="utf-8", newline="\n")
    code, screen, errors = run([find_bash(), "../steps.sh"], project, 600)
    if code == 0:
        return []
    number, _, after = errors.rpartition("@@")[2].partition("\n")
    command = commands[int(number)] if number.isdigit() else "?"
    return ["A stranger stops here", f"Ran      : {command}", f"Found    : {last(screen if not after.strip() else '', after)}"]


def key(line):
    name, _, version = line.partition("==")
    return re.sub(r"[-_.]+", "-", name).lower(), version



def pins(python):
    path = Path("requirements.txt")
    if not path.exists():
        return ["There is no requirements.txt here"]
    lines = [line.split("#")[0].strip() for line in path.read_text(encoding="utf-8", errors="replace").splitlines()]
    lines = [line for line in lines if line]
    for line in lines:
        if not PIN.fullmatch(line):
            return [f"Found    : {line}", "Expected : name==version. This line is not a pin"]
    if python:
        found = run([python, "-m", "pip", "freeze", "--exclude-editable"], ".")[1].split()
        written = {key(line) for line in lines}
        for line in found:
            if key(line) not in written:
                return [f"Installed : {line}", "It came without a pin. Tomorrow it can be another version"]
    return []


def card():
    """Look at pyproject.toml."""
    if not Path("pyproject.toml").exists():
        return ["There is no pyproject.toml here"]
    try:
        project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8")).get("project", {})
    except tomllib.TOMLDecodeError as error:
        return [f"Stopped  : {error}"]
    if project.get("name") != "stock-alert":
        return ["Expected : name = \"stock-alert\" under [project]"]
    if "requires-python" not in project:
        return ["requires-python is missing under [project]"]

    if not any(re.match(r"prettytable\b", one, re.IGNORECASE) for one in project.get("dependencies", [])):
        return ["prettytable is missing from dependencies"]
    if "stock-alert" not in project.get("scripts", {}):
        return ["The command stock-alert is missing under [project.scripts]"]
    return []


def tool(command, project):
    """Use the installed command with a file that you have not seen."""
    (project / "north.csv").write_text(STOCK, encoding="utf-8", newline="\n")
    products = ["North rice", "North tea", "North oil", "North sugar"]
    for words, count in ((["north.csv", "--below", "8"], 2), (["north.csv"], 3)):
        code, screen, errors = run([command, *words], project)
        found = [product for product in products if product in screen]
        if code != 0 or found != products[:count]:
            return [f"Ran      : stock-alert {' '.join(words)}", f"Expected : {', '.join(products[:count])}",
                    f"Found    : {(', '.join(found) or 'none of them') if code == 0 else last(screen, errors)}"]
    for words, wanted in ((["nothing.csv"], (1,)), (["north.csv", "--below", "five"], (2,)), ([], (2,))):
        code, screen, errors = run([command, *words], project)
        if code not in wanted or "Traceback" in errors:
            return [f"Ran      : stock-alert {' '.join(words)}".rstrip(),
                    f"Expected : one clear line, and exit code {wanted[0]}",
                    f"Found    : exit code {code}, {last(screen, errors)}"]
    if "--below" not in run([command, "--help"], project)[1]:
        return ["stock-alert --help does not mention --below"]
    return []


if not Path("TASK.md").exists():
    print("NOT READY: TASK.md is not here. Check pwd.")
    sys.exit(1)


show(f"Python 3.14      {platform.python_version()}",
     [] if sys.version_info[:2] == (3, 14) else ["Use Python 3.14"])
show("pyproject.toml", card())

commands = readme_commands() if Path("README.md").exists() else []
if not commands:
    show("README.md", ["There is no README.md here, or no command in a code block in it"])
elif not any(re.match(r"stock-alert\s.*--below", command) for command in commands):
    show("README.md", ["It never runs the tool", "Expected : a line that starts with stock-alert, with --below in it"])
else:
    print("Wait     A clean environment, from your README.md", flush=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        project = Path(folder).resolve() / "stranger"
        shutil.copytree(".", project, ignore=SKIP)
        problems = follow(commands, project)
        show("README.md", problems)
        made = next((path.parent for path in project.glob("*/pyvenv.cfg")), None)
        if not made:
            show("a clean environment", ["README.md does not make a virtual environment"])
        python = shutil.which("python", path=str(made / BIN)) if made else None
        show("requirements.txt", pins(python))
        command = shutil.which("stock-alert", path=str(made / BIN)) if made else None
        if command:
            show("stock-alert", tool(command, project))

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")