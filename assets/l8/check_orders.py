# Checks the big exercise of lecture eight, part two. Run it from inside shop-files.
# It copies your scripts to a new project with its own copy of the data, runs clean_orders.py
# there, and compares the two files you write with the ones the rules ask for.
# This file and its screen output are ASCII only.
import csv
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

SCRIPT = "clean_orders.py"
CLEAN = "out/clean.jsonl"
REJECTED = "out/rejected.csv"
HEADER = ["order", "product", "quantity", "date", "reason"]
LAST_DAY = datetime.strptime("20/12/2026", "%d/%m/%Y")
not_ready = []


def show(state, name, detail="", lines=()):
    print(f"{state:<8} {name:<16}{detail}".rstrip())
    for line in lines:
        print("         " + line)
    if state != "OK":
        not_ready.append(name)


def expected():
    """The two files the rules ask for, worked out here, not taken from your output."""
    prices = json.loads(Path("data/prices.json").read_text(encoding="utf-8"))
    with Path("data/new_orders.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    clean, bad = [], []
    for row in rows:
        reason = ""
        if "" in row.values():
            reason = "missing"
        elif not row["quantity"].isdigit() or int(row["quantity"]) < 1:
            reason = "quantity"
        elif row["product"] not in prices:
            reason = "product"
        elif datetime.strptime(row["date"], "%d/%m/%Y") > LAST_DAY:
            reason = "date"
        if reason:
            bad.append(dict(row, reason=reason))
            continue
        clean.append({
            "order": row["order"],
            "product": row["product"],
            "quantity": int(row["quantity"]),
            "date": datetime.strptime(row["date"], "%d/%m/%Y").date().isoformat(),
            "total": int(row["quantity"]) * prices[row["product"]],
        })
    return clean, bad


def first_difference(want, got):
    """(line number, key, expected value, found value) for the first row that differs."""
    for number in range(max(len(want), len(got))):
        a = want[number] if number < len(want) else {}
        b = got[number] if number < len(got) else {}
        for key in a:
            if a.get(key) != b.get(key):
                return number + 1, key, a.get(key), b.get(key)
        for key in b:
            if key not in a:
                return number + 1, key, None, b.get(key)
    return None


def read_jsonl(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def check_clean(project, want):
    path = project / CLEAN
    if not path.exists():
        return ["There is no " + CLEAN]
    try:
        got = read_jsonl(path)
    except json.JSONDecodeError as error:
        return ["Not one JSON object on every line", str(error)]
    problem = first_difference(want, got)
    if not problem:
        return []
    line, key, was, now = problem
    return [f"Data     : good and bad orders", f"Line     : {line}", f"Key      : {key}",
            f"Expected : {json.dumps(was)}", f"Found    : {json.dumps(now)}"]


def check_rejected(project, want):
    path = project / REJECTED
    if not path.exists():
        return ["There is no " + REJECTED]
    got = list(csv.DictReader(path.open(encoding="utf-8", newline="")))
    for number in range(max(len(want), len(got))):
        a = want[number] if number < len(want) else {}
        b = got[number] if number < len(got) else {}
        if a != b:
            text = lambda row: ",".join(str(row.get(k, "")) for k in HEADER)
            return ["Data     : good and bad orders", f"Line     : {number + 1}",
                    f"Expected : {text(a)}", f"Found    : {text(b)}"]
    return []


def run_once(folder, clean, bad):
    project = Path(folder) / "project"
    shutil.copytree("scripts", project / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    (project / "data").mkdir()
    for name in ("new_orders.csv", "prices.json"):
        shutil.copyfile(Path("data") / name, project / "data" / name)
    words = [sys.executable, "-B", "-X", "warn_default_encoding", f"scripts/{SCRIPT}"]
    done = subprocess.run(words, cwd=project, stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=20)
    if done.returncode != 0:
        last = done.stderr.decode("utf-8", errors="replace").splitlines()[-1]
        return None, ["Data     : good and bad orders", f"Stopped  : {ascii(last)[1:-1]}"]
    return project, None


if not Path("scripts").is_dir():
    print("NOT READY: there is no scripts folder here. Check pwd.")
    sys.exit(1)

right_python = sys.version_info[:2] == (3, 14)
show("OK" if right_python else "WRONG", "Python 3.14", __import__("platform").python_version())

path = Path("scripts") / SCRIPT
if not path.exists():
    show("MISSING", SCRIPT)
elif not path.read_bytes().isascii():
    show("WRONG", SCRIPT, lines=["A letter is not ASCII. Keep the script in English"])
else:
    show("OK", SCRIPT)
    want_clean, want_bad = expected()
    with tempfile.TemporaryDirectory() as folder:
        project, failed = run_once(folder, want_clean, want_bad)
        if failed:
            show("WRONG", SCRIPT, lines=failed)
        else:
            show("WRONG" if check_clean(project, want_clean) else "OK", "clean.jsonl",
                 lines=check_clean(project, want_clean))
            show("WRONG" if check_rejected(project, want_bad) else "OK", "rejected.csv",
                 lines=check_rejected(project, want_bad))

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")
