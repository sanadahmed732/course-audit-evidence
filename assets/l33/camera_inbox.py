# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-inbox, with one mistake that is there on purpose, and commits them.
#   python ../camera_inbox.py 1   for cue 16
#   python ../camera_inbox.py 2   for cue 33-P17
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-inbox"

files = {
    "1": {
        "stock.py": r'''# Loads every new stock count of stockbox/: python stock.py
import csv
import json
from pathlib import Path

from keep import loaded, refuse, save_clean, save_rejects, write_log

BOX = Path("stockbox")
ENDINGS = (".csv", ".jsonl", ".part")


def read(path):
    if path.suffix == ".csv":
        with open(path, encoding="utf-8-sig", newline="") as file:
            return list(csv.DictReader(file, delimiter=";"))
    with open(path, encoding="utf-8") as file:
        return [json.loads(line) for line in file]


done = loaded()
for path in sorted(BOX.iterdir()):
    ours = path.name.startswith("stock_") and path.suffix in ENDINGS
    if ours and path.name not in done:
        rows = read(path)
        save_clean(path, rows)
        write_log(path, rows)
''',
    },
    "2": {
        "stock.py": r'''# Loads every new stock count of stockbox/: python stock.py
import csv
import json
from pathlib import Path

from keep import loaded, refuse, save_clean, save_rejects, write_log

BOX = Path("stockbox")
ENDINGS = (".csv", ".jsonl")
NEEDED = ("item_id", "counted_at", "pieces", "shelf")


def one_line(line):
    try:
        return json.loads(line)
    except ValueError:
        return {"broken": line.strip()}


def read(path):
    if path.suffix == ".csv":
        with open(path, encoding="utf-8-sig", newline="") as file:
            return list(csv.DictReader(file, delimiter=";"))
    with open(path, encoding="utf-8") as file:
        return [one_line(line) for line in file]


def day_of(path):
    return path.stem.split("_")[2]


def check(row, day):
    if "broken" in row:
        return None, "the line is not JSON"
    for name in NEEDED:
        if row.get(name) in (None, ""):
            return None, f"{name} is empty"
    try:
        clean = row | {"item_id": int(row["item_id"]), "pieces": int(row["pieces"])}
    except ValueError:
        return None, "a number cannot be read"
    if clean["pieces"] < 0:
        return None, "pieces is below zero"
    if clean["counted_at"][:10].replace("-", "") != day:
        return None, "counted_at is on another day"
    return clean, None


def load(path):
    try:
        rows = read(path)
    except ValueError:
        refuse(path, 0, "nobody can read it")
        return
    lost = [name for name in NEEDED if not any(name in row for row in rows)]
    if lost:
        refuse(path, len(rows), "no column " + " ".join(lost))
        return
    good, bad = [], []
    for line, row in enumerate(rows, 2 if path.suffix == ".csv" else 1):
        clean, why = check(row, day_of(path))
        if clean:
            good.append(clean)
        else:
            bad.append([line, why, row])
    save_clean(path, good)
    save_rejects(path, bad)
    write_log(path, rows, bad)


done = loaded()
files = [path for path in sorted(BOX.iterdir()) if path.name.startswith("stock_") and path.suffix in ENDINGS]
files = [path for path in files if day_of(path) == max(map(day_of, files))]
for path in files:
    if path.name not in done:
        load(path)
''',
    },
}
messages = {"1": "Load the stock counts as they come", "2": "Check each stock count and keep what we refuse"}


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)


if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-inbox here.")
    sys.exit(1)
git("add", ".")
git("commit", "--allow-empty", "-m", "Keep the work of the lecture")
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
