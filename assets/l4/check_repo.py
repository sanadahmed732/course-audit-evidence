# Checks the work of lecture four. Run it from inside /c/course/04/orders-report:
#   python ../check_repo.py            for part one, on your computer only
#   python ../check_repo.py --part 2   for part two, after the last git pull
# It only reads. Screen output is ASCII only.
import argparse
import subprocess
import sys
from pathlib import Path

CONFLICT_TEST = Path(__file__).resolve().parent / "conflict-test"
missing = []


def git(*words):
    """Run one git command and return its text, or None if git refused."""
    done = subprocess.run(
        ["git", *words], capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    return done.stdout.strip() if done.returncode == 0 else None


def check(name, ok, detail=""):
    print(f"{'OK     ' if ok else 'MISSING'}  {name:<18}{detail}".rstrip())
    if not ok:
        missing.append(name)


def secret_checks():
    check(".env is ignored", git("check-ignore", ".env") == ".env")
    check(".env never saved", git("log", "--all", "--format=%h", "--", ".env") == "")


def part_one():
    merged = (git("branch", "--merged", "main", "--format=%(refname:short)") or "").splitlines()
    rules = (git("show", "main:.gitignore") or "").splitlines()
    settings = CONFLICT_TEST / "settings.py"
    solved = settings.is_file() and "TARGET = 15" in settings.read_text(encoding="ascii").splitlines()
    clean = git("-C", str(CONFLICT_TEST), "status", "--porcelain") == ""
    joined = git("-C", str(CONFLICT_TEST), "merge-base", "--is-ancestor", "new-target", "main") is not None
    check("On main", git("branch", "--show-current") == "main")
    check("Work all saved", git("status", "--porcelain") == "")
    check("Conflict solved", solved and clean and joined)
    check("ignore-temp merged", "ignore-temp" in merged)
    check("*.tmp on main", "*.tmp" in [rule.strip() for rule in rules])
    secret_checks()


def part_two():
    commits = (git("log", "--format=%s", "main") or "").splitlines()
    files = (git("ls-tree", "-r", "--name-only", "main") or "").splitlines()
    branches = (git("branch", "-r", "--format=%(refname:lstrip=3)") or "").splitlines()
    others = [name for name in branches if name not in ("main", "HEAD")]
    requests = [line for line in commits if line.startswith("Merge pull request #")]
    check("Commits", len(commits) >= 5, str(len(commits)))
    check("Work all saved", git("status", "--porcelain") == "")
    check("README on main", "README.md" in files)
    check("Branch on GitHub", bool(others), ", ".join(others))
    check("Merged requests", len(requests) >= 2, str(len(requests)))
    check("Same as GitHub", bool(git("rev-parse", "main")) and git("rev-parse", "main") == git("rev-parse", "origin/main"))
    secret_checks()


reader = argparse.ArgumentParser(prog="check_repo.py", description="Check the work of lecture four")
reader.add_argument("--part", type=int, choices=(1, 2), default=1, help="the part of the lecture")
part = reader.parse_args().part

if git("rev-parse", "--is-inside-work-tree") != "true":
    print("NOT READY: this folder is not a repository. Check pwd.")
    sys.exit(1)

part_one() if part == 1 else part_two()
if missing:
    print("NOT READY: " + ", ".join(missing))
    sys.exit(1)
print("READY")