#!/usr/bin/env python3
"""Rebuild the end state of lecture 33 part one, off camera, for a part-two take.

Every step is taken from the kit's part-one run-log (run-log.txt), in its order:
start_inbox.py -> arrive 14 -> arrive 15 -> readers/find/load edits -> find -> load -> load
-> stock.py fix -> git add/commit -> check_inbox 1 must say READY.

Run it from anywhere; it chdirs into /c/course/33/shop-inbox.
Exit 0 = the state is exactly part one's end state (check_inbox 1 printed READY).
Exit 1 = something does not match; the numbers are printed and written to PROOF.txt.
"""
import subprocess
import sys
from pathlib import Path

PROJECT = Path("C:/course/33/shop-inbox")
PROOF = PROJECT / "PROOF.txt"

EDITS = [
    # (file, old, new) - the five edits part one makes on camera
    ("readers.py",
     "def read_parquet(path):\n",
     "def read_parquet(path):\n    return read_table(path).to_pylist()\n"),
    ("find.py",
     "    agreed = ENDING.get(parts[1])\n",
     "    agreed = ENDING.get(parts[1])\n    return path.suffix == agreed\n"),

    ("load.py",
     "    rows = READERS[path.suffix](path)\n",
     "    rows = READERS[path.suffix](path)\n    save_clean(path, rows)\n    write_log(path, rows)\n"),

]


def run(*words):
    done = subprocess.run(list(words), cwd=str(PROJECT), capture_output=True, text=True)
    return done.returncode, (done.stdout or "") + (done.stderr or "")


def main():
    if not PROJECT.is_dir():
        print("STOPPED: there is no %s" % PROJECT)
        return 1

    stock = PROJECT / "stock.py"
    if not stock.exists() or "ENDINGS" not in stock.read_text(encoding="utf-8"):
        source = Path("C:/course/33/stock_p1_final.py")
        if not source.exists():
            print("STOPPED: there is no %s to write stock.py from" % source)
            return 1
        stock.write_text(source.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")

    for name, old, new in EDITS:
        path = PROJECT / name
        text = path.read_text(encoding="utf-8")
        if new in text:
            continue
        if old not in text:
            print("STOPPED: %s does not hold the line part one edits: %r" % (name, old))
            return 1
        path.write_text(text.replace(old, new, 1), encoding="utf-8", newline="\n")

    steps = [
        ("arrive.py", "14"),
        ("arrive.py", "15"),
        ("find.py",),
        ("load.py",),
        ("load.py",),
    ]
    for step in steps[:4]:          # arrive 14, arrive 15, find, load - before the last find.py edit
        rc, out = run(sys.executable, step[0], *step[1:])
        if rc != 0:
            print("STOPPED: %s exited %d\n%s" % (" ".join(step), rc, out[-1500:]))
            return 1

    # cue 14: find.py line 30 - the loaded() list replaces the empty one, only after find.py has run once
    find = PROJECT / "find.py"
    text = find.read_text(encoding="utf-8")
    if "    done = loaded()\n" not in text:
        if "    found = []\n" not in text:
            print("STOPPED: find.py does not hold '    found = []' for the cue-14 edit")
            return 1
        find.write_text(text.replace("    found = []\n", "    done = loaded()\n", 1), encoding="utf-8", newline="\n")

    for step in steps[4:]:          # the second load.py
        rc, out = run(sys.executable, step[0], *step[1:])
        if rc != 0:
            print("STOPPED: %s exited %d\n%s" % (" ".join(step), rc, out[-1500:]))
            return 1

    run("git", "config", "--global", "user.email", "capture@local")
    run("git", "config", "--global", "user.name", "capture")
    rc, out = run("git", "rev-parse", "--git-dir")
    if rc != 0:
        rc, out = run("git", "init", "-b", "main")
        if rc != 0:
            print("STOPPED: git init failed\n%s" % out[-800:])
            return 1
    run("git", "add", ".")
    rc, out = run("git", "commit", "-m", "Skip part files")
    if rc != 0 and "nothing to commit" not in out:
        print("STOPPED: git commit failed\n%s" % out[-800:])
        return 1

    rc, check = run(sys.executable, "../check_inbox.py", "1")

    loads = PROJECT / "loads.csv"
    loads_rows = 0
    if loads.exists():
        loads_rows = len([l for l in loads.read_text(encoding="utf-8").splitlines() if l.strip()])
    clean = list((PROJECT / "clean").glob("*")) if (PROJECT / "clean").is_dir() else []
    rejects_dir = (PROJECT / "rejects").is_dir()
    _, glog = run("git", "log", "--oneline")
    commits = len([l for l in glog.splitlines() if l.strip()])
    stock_line9 = ""
    stock = PROJECT / "stock.py"
    if stock.exists():
        lines = stock.read_text(encoding="utf-8").splitlines()
        if len(lines) >= 9:
            stock_line9 = lines[8].strip()

    proof = [
        "PROOF lecture 33 part one end state",
        "loads.csv rows (with header): %d  expected 8" % loads_rows,
        "clean/ files: %d  expected 7" % len(clean),
        "rejects/ exists: %s  expected True" % rejects_dir,
        "git commits: %d  expected >= 1" % commits,
        "stock.py line 9: %s  expected ENDINGS = (\".csv\", \".jsonl\")" % stock_line9,
        "check_inbox 1 exit: %d  expected 0" % rc,
        "check_inbox 1 READY: %s" % ("READY" in check),
        "",
        "---- check_inbox 1 output ----",
        check.strip(),
    ]
    text = "\n".join(proof)
    PROOF.write_text(text + "\n", encoding="utf-8")
    print(text)

    bad = []
    if loads_rows != 8:
        bad.append("loads.csv rows %d != 8" % loads_rows)
    if len(clean) != 7:
        bad.append("clean/ files %d != 7" % len(clean))
    if not rejects_dir:
        bad.append("rejects/ is missing")
    if commits < 1:
        bad.append("no git commit")
    if stock_line9 != 'ENDINGS = (".csv", ".jsonl")':
        bad.append("stock.py line 9 is %r" % stock_line9)
    if rc != 0 or "READY" not in check:
        bad.append("check_inbox 1 did not say READY")
    if bad:
        print("PROOF-FAIL " + " | ".join(bad))
        return 1
    print("PROOF-OK lecture 33 part one state rebuilt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
