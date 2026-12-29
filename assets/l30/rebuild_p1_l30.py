#!/usr/bin/env python3
"""Rebuild the end state of lecture 30 part one, off camera, for a part-two take.

Order is the kit's part-one run-log (lec30-cues.json), not memory:
cue 3  start_profile.py, git init/commit/tag lecture29, CREATE DATABASE profile, tables.sql, cat map.csv
cue 6  map.csv line 1 and line 4, then python sources.py map.csv
cue 8  size.sql lines 2-5, then psql -d profile -f size.sql
cue 13 map.csv line 2, then python sources.py map.csv
cue 14 profile.md lines 2-11, git add/commit
cue 16 python camera_profile.py 1 (writes refundsize.sql / refundprofile.md / refundmap.csv),
       then refundsize.sql line 3 and refundprofile.md line 9, git add/commit,
       then python ../check_profile.py --part 1 must say READY.

Run from anywhere; it chdirs into /c/course/30/shop-profile.
Exit 0 = part one's end state; exit 1 = something does not match (numbers printed and written to PROOF.txt).
"""
import os
import subprocess
import sys
from pathlib import Path

PROJECT = Path("C:/course/30/shop-profile")
HOME30 = Path("C:/course/30")
PROOF = PROJECT / "PROOF.txt"
PGENV = "/c/course/17/shop-db/pg.env"
# Windows `bash` on PATH is WSL bash, which cannot see /c/... ; the psql calls must go through Git Bash.
GITBASH = "C:/Program Files/Git/bin/bash.exe"

MAP_FIX = {
    1: "target,source,rule,known,seen",
    4: "sales,shop.orders.items_amount,add up the orders that are not cancelled,yes,amount holds the delivery fee in all 1969 lines",
}
MAP_FIX_2 = "week_start,shop.orders.ordered_at,the Saturday on or before the day in Cairo time,yes,the first hour is 8 and we open at 10: it is UTC"

SIZE_BLOCK = [
    "SELECT count(*) AS lines, count(DISTINCT order_id) AS orders,",
    "    min(ordered_at)::date AS first_day, max(ordered_at)::date AS last_day,",
    "    count(DISTINCT order_id) / count(DISTINCT ordered_at::date) AS orders_a_day",
    "FROM shop.orders;",
]

PROFILE_BLOCK = [
    "",
    "- one_line: one step of one order",
    "- lines: 1969",
    "- orders: 1786",
    "- arrives: every night at 23:30",
    "- missing_nights: 2",
    "- clock: ordered_at is UTC",
    "- asked_age_hours: 9",
    "- age_hours: 11",
    "- fresh_enough: no",
]


PSQL_SHIM = "/c/vscode/bin/psql"
PSQL_CANDIDATES = ["/c/Users/runneradmin/pgsql/bin/psql.exe", "/c/pg18/pgsql/bin/psql.exe",
                   "/c/tools/pgsql/bin/psql.exe", "/c/Program Files/PostgreSQL/18/bin/psql.exe"]


def ensure_psql():
    """Return the directory that holds a real psql.exe, or None.

    The harness shim in /c/vscode/bin is a bash script: bash runs it, but Python's subprocess on Windows
    cannot exec it (the kit's sources.py and check_profile.py call `psql` themselves). So the real
    psql.exe directory goes first on PATH for every child process."""
    for exe in PSQL_CANDIDATES:
        win = exe.replace("/c/", "C:/")
        if Path(win).exists():
            if not Path("C:/vscode/bin/psql").exists():
                Path("C:/vscode/bin").mkdir(parents=True, exist_ok=True)
                Path("C:/vscode/bin/psql").write_text(
                    '#!/bin/bash\nexec "%s" "$@"\n' % exe, encoding="utf-8", newline="\n")
            return str(Path(win).parent).replace("\\", "/")
    return None


PSQL_ENV = dict(os.environ)


def run(*words, cwd=None):
    done = subprocess.run(list(words), cwd=str(cwd or PROJECT), capture_output=True, text=True, env=PSQL_ENV)
    return done.returncode, (done.stdout or "") + (done.stderr or "")


def read(name):
    return (PROJECT / name).read_text(encoding="utf-8")


def write(name, text):
    (PROJECT / name).write_text(text, encoding="utf-8", newline="\n")


def main():
    if not PROJECT.is_dir():
        print("STOPPED: there is no %s" % PROJECT)
        return 1

    psql_dir = ensure_psql()
    if not psql_dir:
        print("STOPPED: no psql.exe found on this runner")
        return 1
    PSQL_ENV["PATH"] = psql_dir + ";" + "C:/vscode/bin;" + PSQL_ENV.get("PATH", "")
    print("PROOF psql on PATH: " + psql_dir)

    # cue 3 also opens the project's history, and cue 16's camera_profile.py commits into it:
    # a shop-profile that is not a repo makes camera_profile.py stop with
    # "fatal: not a git repository (or any of the parent directories): .git"
    run("git", "init", "-b", "main")
    run("git", "config", "user.name", "Ahmed Sanad")
    run("git", "config", "user.email", "sanadahmed732@users.noreply.github.com")
    run("git", "config", "init.defaultBranch", "main")
    run("git", "add", ".")
    run("git", "commit", "--allow-empty", "-m", "Start with the map of lecture 29")
    run("git", "tag", "lecture29")
    rc, out = run("git", "log", "--oneline")
    if not out.strip():
        print("STOPPED: git init left no commit in %s" % PROJECT)
        return 1

    # cue 3 - the database the whole lecture reads
    run(GITBASH, "-lc", "source %s && /c/vscode/bin/psql -X -w -c 'CREATE DATABASE profile'" % PGENV)
    rc, out = run(GITBASH, "-lc", "source %s && /c/vscode/bin/psql -X -w -d profile -f tables.sql" % PGENV)
    if rc != 0:
        print("STOPPED: tables.sql exited %d\n%s" % (rc, out[-1200:]))
        return 1

    # cue 6 and cue 13 - the map
    lines = read("map.csv").splitlines()
    lines[0] = MAP_FIX[1]
    lines[3] = MAP_FIX[4]
    lines[1] = MAP_FIX_2
    write("map.csv", "\n".join(lines) + "\n")
    rc, out = run(sys.executable, "sources.py", "map.csv")
    if rc != 0:
        print("STOPPED: sources.py exited %d\n%s" % (rc, out[-1200:]))
        return 1

    # cue 8 - size.sql
    size = read("size.sql").splitlines()
    if SIZE_BLOCK[0] not in size:
        write("size.sql", "\n".join(size + SIZE_BLOCK) + "\n")
    rc, out = run(GITBASH, "-lc", "source %s && /c/vscode/bin/psql -X -w -d profile -f size.sql" % PGENV)
    if rc != 0:
        print("STOPPED: size.sql exited %d\n%s" % (rc, out[-1200:]))
        return 1

    # cue 14 - profile.md
    prof = read("profile.md").splitlines()
    if "- one_line: one step of one order" not in prof:
        write("profile.md", "\n".join(prof + PROFILE_BLOCK) + "\n")
    run("git", "add", ".")
    run("git", "commit", "-m", "Profile the size and the age, and correct 2 lines of the map")

    # cue 16 - the refunds files come from camera_profile.py, then the two edits
    rc, out = run(sys.executable, str(HOME30 / "camera_profile.py"), "1")
    if rc != 0:
        print("STOPPED: camera_profile.py 1 exited %d\n%s" % (rc, out[-1200:]))
        return 1
    rs = read("refundsize.sql").splitlines()
    if len(rs) < 3:
        print("STOPPED: refundsize.sql has %d lines, cue 16 changes line 3" % len(rs))
        return 1
    rs[2] = "    SELECT max(data_until) AS data_until"
    write("refundsize.sql", "\n".join(rs) + "\n")
    rp = read("refundprofile.md").splitlines()
    if len(rp) < 9:
        print("STOPPED: refundprofile.md has %d lines, cue 16 changes line 9" % len(rp))
        return 1
    rp[8] = "- age_hours: 13"
    write("refundprofile.md", "\n".join(rp) + "\n")
    run("git", "add", ".")
    run("git", "commit", "-m", "Measure the age from the data")

    rc, check = run(sys.executable, "../check_profile.py", "--part", "1")

    map_now = read("map.csv").splitlines()
    _, glog = run("git", "log", "--oneline")
    commits = len([l for l in glog.splitlines() if l.strip()])
    _, tables = run(GITBASH, "-lc", "source %s && /c/vscode/bin/psql -X -w -d profile -At -c \"SELECT count(*) FROM information_schema.tables WHERE table_schema='shop'\"" % PGENV)
    shop_tables = tables.strip().splitlines()[-1] if tables.strip() else "?"

    proof = [
        "PROOF lecture 30 part one end state",
        "map.csv line 1: %s" % map_now[0],
        "map.csv line 2: %s" % map_now[1],
        "map.csv line 4: %s" % map_now[3],
        "git commits: %d  expected >= 3" % commits,
        "shop.* tables: %s  expected > 0" % shop_tables,
        "check_profile --part 1 exit: %d  expected 0" % rc,
        "check_profile --part 1 READY: %s" % ("READY" in check),
        "",
        "---- check_profile --part 1 output ----",
        check.strip(),
    ]
    text = "\n".join(proof)
    PROOF.write_text(text + "\n", encoding="utf-8")
    print(text)

    bad = []
    if map_now[0] != MAP_FIX[1]:
        bad.append("map.csv line 1")
    if map_now[1] != MAP_FIX_2:
        bad.append("map.csv line 2")
    if map_now[3] != MAP_FIX[4]:
        bad.append("map.csv line 4")
    if commits < 3:
        bad.append("commits %d < 3" % commits)
    try:
        if int(shop_tables) <= 0:
            bad.append("no shop tables")
    except ValueError:
        bad.append("could not count shop tables")
    if rc != 0 or "READY" not in check:
        bad.append("check_profile --part 1 did not say READY")
    if bad:
        print("PROOF-FAIL " + " | ".join(bad))
        return 1
    print("PROOF-OK lecture 30 part one state rebuilt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
