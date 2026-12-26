# Checks the exercise of part one of lecture eight. Run it from inside shop-files.
# It copies your scripts to a new empty project with its own data/stock.csv, runs
# low_stock.py there, and compares the file you write byte for byte.
# This file and its screen output are ASCII only. Arabic names are written as codes.
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = "low_stock.py"
RESULT = "out/low_stock.csv"
HEADER = "product,name,units"
RICE = "\u0623\u0631\u0632"
TEA = "\u0634\u0627\u064a"
CHEESE = "\u062c\u0628\u0646\u0629"

# Each day has the lines of stock.csv, then the lines that should be written.
DAYS = {
    "five products": (
        [f"Rice 5 kg,{RICE},9", f"Tea 250 g,{TEA},10", f'"Cheese, white",{CHEESE},3',
         f'Rice 1 kg,"{RICE}, {TEA}",100', f"Tea 1 kg,{TEA},0"],
        [f"Rice 5 kg,{RICE},9", f'"Cheese, white",{CHEESE},3', f"Tea 1 kg,{TEA},0"],
    ),
    "next day, one low product": (
        [f"Rice 5 kg,{RICE},25", f'"Cheese, white","{CHEESE}, {RICE}",8'],
        [f'"Cheese, white","{CHEESE}, {RICE}",8'],
    ),
    "nothing is low": ([f"Tea 250 g,{TEA},30"], []),
}
not_ready = []


def show(state, name, detail="", lines=()):
    print(f"{state:<8} {name:<16}{detail}".rstrip())
    for line in lines:
        print("         " + line)
    if state != "OK":
        not_ready.append(name)


def plain(data):
    """Bytes as one ASCII line."""
    text = data.decode("utf-8", errors="backslashreplace")
    return text.encode("ascii", errors="backslashreplace").decode("ascii")


def difference(expected, path):
    """Return the lines that explain the first difference, or an empty list."""
    if not path.exists():
        return [f"There is no {RESULT}"]
    found = path.read_bytes()
    if found == expected:
        return []
    if found.startswith(b"\xef\xbb\xbf"):
        return ['Hidden mark at the start. Write with encoding="utf-8"']
    if found.replace(b"\r", b"") == expected.replace(b"\r", b""):
        return ['Line endings differ. Open the file to write with newline=""']
    wanted, got = expected.splitlines(), found.splitlines()
    for number in range(max(len(wanted), len(got))):
        was = plain(wanted[number]) if number < len(wanted) else "(no line)"
        now = plain(got[number]) if number < len(got) else "(no line)"
        if was != now:
            return [f"Line     : {number + 1}", f"Expected : {was}", f"Found    : {now}"]
    return ["Line endings differ. Write the file with the csv module"]


def run_days(folder):
    """Run the script once for each day. Return the first problem, or an empty list."""
    project = Path(folder) / "project"
    shutil.copytree("scripts", project / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    (project / "data").mkdir()
    for name, (stock, low) in DAYS.items():
        text = "\n".join([HEADER, *stock]) + "\n"
        (project / "data" / "stock.csv").write_bytes(text.encode("utf-8"))
        words = [sys.executable, "-B", "-X", "warn_default_encoding", f"scripts/{SCRIPT}"]
        try:
            done = subprocess.run(words, cwd=project, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=10)
        except subprocess.TimeoutExpired:
            return [f"Data     : {name}", "Stopped  : still running after 10 seconds"]
        errors = done.stderr.decode("utf-8", errors="replace").splitlines()
        if done.returncode != 0:
            return [f"Data     : {name}", f"Stopped  : {ascii(errors[-1])[1:-1]}"]
        for line in errors:
            if "EncodingWarning" in line:
                number = line.split(": EncodingWarning")[0].split(":")[-1]
                return [f'Line {number} opens a file without encoding="utf-8"']
        expected = "\r\n".join([HEADER, *low]) + "\r\n"
        problem = difference(expected.encode("utf-8"), project / RESULT)
        if problem:
            return [f"Data     : {name}", *problem]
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
    with tempfile.TemporaryDirectory() as folder:
        problem = run_days(folder)
    show("WRONG" if problem else "OK", SCRIPT, lines=problem)

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")