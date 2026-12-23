# Checks the repository from this lecture. Run it from inside orders-report.
# It only reads. Screen output is ASCII only.
import subprocess
import sys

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


if git("rev-parse", "--is-inside-work-tree") != "true":
    print("NOT READY: this folder is not a repository. Check pwd.")
    sys.exit(1)

commits = (git("log", "--format=%s", "main") or "").splitlines()
files = (git("ls-tree", "-r", "--name-only", "main") or "").splitlines()
branches = (git("branch", "--format=%(refname:short)") or "").splitlines()
others = [name for name in branches if name != "main"]
merges = (git("log", "--merges", "--format=%s", "main") or "").splitlines()
readme = git("show", "main:README.md") or ""
env_history = git("log", "--all", "--format=%h", "--", ".env")

ignored = git("check-ignore", ".env")
unsaved = git("status", "--porcelain")

check("Commits", len(commits) >= 5, str(len(commits)))
check("Work all saved", unsaved == "")
check("README on main", "README.md" in files)
check("Branches", bool(others), ", ".join(others))
check("Merged branches", len(merges) >= 2, str(len(merges)))
check("README says how", "## Run" in readme, "the Run section is there")
check(".env is ignored", ignored == ".env")
check(".env never saved", env_history == "")

if missing:
    print("NOT READY: " + ", ".join(missing))
    sys.exit(1)
print("READY")
