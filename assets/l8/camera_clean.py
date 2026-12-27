# Off camera: puts the learner's own first attempt at the big exercise into the project and
# runs it once, so the film starts from a real wrong answer instead of an empty folder.
# This file and its screen output are ASCII only.
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT = Path("/c/course/08/shop-files")
ATTEMPT = Path(__file__).resolve().parent / "clean_orders.py"

if not PROJECT.is_dir():
    print("STOPPED: there is no 08/shop-files yet.")
    sys.exit(1)
shutil.copyfile(ATTEMPT, PROJECT / "scripts" / "clean_orders.py")
done = subprocess.run([sys.executable, "scripts/clean_orders.py"], cwd=PROJECT,
                      stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
if done.returncode != 0:
    print("STOPPED: the attempt did not run: " + done.stderr.decode("utf-8", "replace").splitlines()[-1])
    sys.exit(1)
print("Ready to record")
