# FOR THE RECORDING ONLY. Do not give this file to learners.
# Does the part of an exercise that is not filmed. Copy it into /c/course/04, then, from inside orders-report:
#   python ../camera_repo.py 1   before cue 27: the branch ignore-temp is saved, and not merged
#   python ../camera_repo.py 2   before cue 4-P18: the branch show-biggest is saved and pushed
# After number 2, open the pull request in the browser, merge it, and keep the branch.
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "orders-report"


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: git " + " ".join(words))
        print(ascii(done.stderr.strip())[1:-1][:200])
        sys.exit(1)
    return done.stdout.strip()


def change(name, old, new):
    path = PROJECT / name
    text = path.read_text(encoding="ascii")
    if old not in text:
        print(f"STOPPED: {name} is not as the cues before leave it.")
        sys.exit(1)
    path.write_text(text.replace(old, new), encoding="ascii")


number = sys.argv[1] if len(sys.argv) == 2 else ""
if number not in ("1", "2"):
    print("Type 1 or 2 after the file name.")
    sys.exit(1)
if git("branch", "--show-current") != "main" or git("status", "--porcelain"):
    print("STOPPED: be on main, with all work saved.")
    sys.exit(1)
if number == "1":
    git("switch", "-c", "ignore-temp")
    change(".gitignore", "logs/", "logs/\n*.tmp")
    git("add", ".gitignore")
    git("commit", "-m", "Ignore temporary files")
    git("switch", "main")
else:
    git("switch", "-c", "show-biggest")
    change("scripts/report.py", "SHOW_BIGGEST = False", "SHOW_BIGGEST = True")
    git("add", "scripts/report.py")
    git("commit", "-m", "Show the biggest order")
    git("push", "-u", "origin", "show-biggest")
print("Ready to record")