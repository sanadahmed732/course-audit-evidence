# Checks the two jobs of lecture forty-nine. Run it from inside daily-job, with Docker Desktop running:
#   python ../check_box.py 1
#   python ../check_box.py 2
# It copies your files to a new folder, runs your script or builds your image there with data of its own, and removes what it made.
# It never changes your files, your containers or your images. It needs no library. Screen output is ASCII only.
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BASE = "python:3.14.11-slim"
IMAGE = "check-box-prices"
not_ready = []

# This takes the place of day.py in the copy. It says what the container looks like from inside.
PROBE = '''import os, platform, sys
from pathlib import Path
try:
    Path("/app/touched").write_text("x")
    code = "write"
except OSError:
    code = "read only"
day = os.environ.get("DAY", "")
Path("/out").mkdir(exist_ok=True)
Path("/out", "probe.txt").write_text("|".join([platform.system(), platform.python_version(), day, code]))
sys.exit(7 if day == "2027-01-07" else 0)
'''


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        line = str(line).replace(str(root), "(copy)").replace(root.as_posix(), "(copy)")
        print("         " + line.encode("ascii", "backslashreplace").decode()[:140], flush=True)
    if problems:
        not_ready.append(name)


def run(*words, cwd=None):
    done = subprocess.run([str(word) for word in words], cwd=cwd, capture_output=True, encoding="utf-8", errors="replace")
    return done.returncode, done.stdout, done.stderr


def last(text):
    lines = [line.strip() for line in text.splitlines() if line.strip() and "docker run --help" not in line and "docker --help" not in line]
    return lines[-1] if lines else "(it said nothing)"


def bash():
    """The bash of Git. Windows has another bash.exe that belongs to WSL, and that one is not wanted."""
    for folder in os.environ["PATH"].split(os.pathsep):
        for name in ("bash.exe", "bash"):
            path = Path(folder or ".", name)
            if path.is_file() and "system32" not in str(path).lower() and "windowsapps" not in str(path).lower():
                return path
    return None


def one_day(place):
    """Part one: run_day.sh, with a probe in place of day.py."""
    if not Path("run_day.sh").is_file():
        return ["There is no run_day.sh"]
    if b"\r" in Path("run_day.sh").read_bytes():
        return ["run_day.sh has Windows line endings, and bash stops at them", "In VS Code, click CRLF at the bottom right, choose LF, and save"]
    if "MSYS_NO_PATHCONV=1" not in Path("run_day.sh").read_text(encoding="utf-8", errors="replace"):
        return ["There is no export MSYS_NO_PATHCONV=1. In Git Bash, /app becomes a folder of Windows"]
    if not re.search(r"^[^#\n]*\bdocker\b", Path("run_day.sh").read_text(encoding="utf-8", errors="replace"), re.M):
        return ["There is no docker run in it yet. The first two lines are only the start"]
    (place / "day.py").write_text(PROBE, encoding="ascii", newline="\n")
    before = set(run("docker", "ps", "-aq")[1].split())
    code, _, said = run(bash(), "run_day.sh", "2027-01-05", cwd=place)
    new = set(run("docker", "ps", "-aq")[1].split()) - before
    try:
        if code:
            return [f"bash run_day.sh 2027-01-05 ended with {code}", last(said)]
        path = place / "out" / "probe.txt"
        if not path.is_file():
            return ["The job wrote a file in /out, and the folder out of your machine is empty", "Expected : the file is in out", "Yours    : it was lost with the container"]
        system, version, day, folder = path.read_text(encoding="ascii").split("|")
        for name, want, got in (("The day that the job got", "2027-01-05", day), ("Python in the container", "3.14.11", version), ("The folder /app in the container", "read only", folder)):
            if got != want:
                return [name, f"Expected : {want}", f"Yours    : {got or 'nothing'}"]
        if new:
            return ["The container is still there after the job. docker ps -a shows it", "Expected : it is removed when it ends"]
        code = run(bash(), "run_day.sh", "2027-01-07", cwd=place)[0]
        if code != 7:
            return ["A job that failed ended with 7", "Expected : the script ends with 7 too", f"Yours    : {code}"]
        return []
    finally:
        new = set(run("docker", "ps", "-aq")[1].split()) - before
        if new:
            run("docker", "rm", "-f", *new)


def build(place, tag):
    code, out, said = run("docker", "build", "--progress=plain", "-t", f"{IMAGE}:{tag}", ".", cwd=place)
    return code, out + said


def box(place):
    """Part two: the image of the prices. It gives back what is wrong with Dockerfile, and what is wrong with .dockerignore."""
    later = ["Not checked, because the image was not built"]
    if not Path("prices/Dockerfile").is_file():
        return ["There is no prices/Dockerfile"], later
    text = (place / "Dockerfile").read_text(encoding="utf-8", errors="replace")
    start = re.search(r"^\s*FROM\s+(\S+)", text, re.M | re.I)
    if not start or start[1] != BASE:
        return ["The first image", f"Expected : {BASE}", f"Yours    : {start[1] if start else 'no FROM'}"], later
    shutil.rmtree(place / "data")
    shutil.rmtree(place / "out", ignore_errors=True)
    (place / "data").mkdir()
    (place / "out").mkdir()
    (place / "data" / "prices.csv").write_text("supplier,product,price\nEast,Dates,30.00\nWest,Dates,28.50\nEast,Figs,41.00\n", encoding="ascii")
    (place / ".env").write_text("SHOP_KEY=not-a-real-key-49\n", encoding="ascii")
    (place / "out" / "old.csv").write_text("old\n", encoding="ascii")
    code, said = build(place, 1)
    if code:
        errors = [line for line in said.splitlines() if re.search(r"ERROR|error:", line)]
        return ["docker build stopped :", (errors or [last(said)])[0]], later
    inside = run("docker", "run", "--rm", "--entrypoint", "python", f"{IMAGE}:1", "-c", "import os; print('\\n'.join(os.path.join(a, x) for a, b, c in os.walk('/app') for x in c))")[1].split()
    found = [name for name in ("/app/.env", "/app/data/prices.csv", "/app/out/old.csv") if name in inside]
    ignore = [f"The image has {found[0]} in it", "Who gets the image gets this file too"] if found else []
    if not Path("prices/.dockerignore").is_file():
        ignore = ["There is no prices/.dockerignore"]
    mounts = ("--mount", f"type=bind,src={place / 'data'},dst=/app/data,readonly", "--mount", f"type=bind,src={place / 'out'},dst=/app/out")
    code, out, said = run("docker", "run", "--rm", *mounts, f"{IMAGE}:1")
    path = place / "out" / "cheapest.csv"
    if not re.search(r"^\s*(CMD|ENTRYPOINT)\b", text, re.M | re.I):
        return ["There is no CMD, so docker run does not start prices.py"], ignore
    if code or not path.is_file():
        return [f"docker run ended with {code}, and there is no out/cheapest.csv", last(said or out)], ignore
    if path.read_text(encoding="ascii") != "product,supplier,price\nDates,West,28.50\nFigs,East,41.00\n":
        return ["out/cheapest.csv is not the answer for the prices of the checker"], ignore
    with open(place / "prices.py", "a", encoding="ascii", newline="\n") as file:
        file.write(f"# One more line, {time.time_ns()}.\n")
    code, said = build(place, 2)
    step = re.search(r"^(#\d+) \[[^\]]*\] RUN .*(?:pip|uv).*$", said, re.M)
    if not step or f"{step[1]} CACHED" not in said:
        return ["One line of prices.py changed, and the libraries were installed again", "Expected : needs.txt is copied and installed before the code is copied"], ignore
    return [], ignore


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    names = [one[3:].strip('"') for one in run("git", "status", "--porcelain", "--untracked-files=all")[1].splitlines()]
    if names:
        return ["Not committed : " + ", ".join(names[:6])]
    secret = [name for name in run("git", "ls-files")[1].split() if name.split("/")[-1] == ".env"]
    return [f"{secret[0]} is in Git. A key never goes there"] if secret else []


reader = argparse.ArgumentParser(prog="check_box.py", description="Check the two jobs of lecture forty-nine")
reader.add_argument("part", type=int, choices=(1, 2), help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("day.py").exists():
    print("NOT READY: this is not daily-job. Check pwd.")
    sys.exit(1)
if not shutil.which("docker") or run("docker", "info")[0]:
    print("NOT READY: Docker does not answer. Start Docker Desktop, wait until it says that it is running, then ask again.")
    sys.exit(1)
if not bash():
    print("NOT READY: the bash of Git is not on PATH. Run this in Git Bash.")
    sys.exit(1)
if run("docker", "image", "inspect", BASE)[0]:
    print(f"NOT READY: the image is not here. Type docker pull {BASE}")
    sys.exit(1)

root = Path(tempfile.mkdtemp(prefix="check_box_"))
try:
    place = root / "copy"
    if part == 1:
        shutil.copytree(".", place, ignore=shutil.ignore_patterns(".git", "out", "prices", "later"))
        (place / "out").mkdir()
        show("run_day.sh", one_day(place))
    else:
        shutil.copytree("prices", place)
        first, second = box(place)
        show("prices/Dockerfile", first)
        show("prices/.dockerignore", second)
finally:
    run("docker", "rmi", "-f", f"{IMAGE}:1", f"{IMAGE}:2")
    shutil.rmtree(root, ignore_errors=True)
show("Git", saved())
if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")
