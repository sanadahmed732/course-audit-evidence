# Checks that this computer is ready for the course.
# Screen output is ASCII only.
import platform
import shutil
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
missing = []


def check(name, ok, detail=""):
    print(f"{'OK     ' if ok else 'MISSING'}  {name:<16}{detail}".rstrip())
    if not ok:
        missing.append(name)


print(f"System   {platform.system()} {platform.release()}")
check("Python 3.14", sys.version_info[:2] == (3, 14), platform.python_version())
check("Git", shutil.which("git") is not None)
check("VS Code", shutil.which("code") is not None)
for folder in ("data", "scripts", "logs"):
    check(f"{folder} folder", (PROJECT / folder).is_dir())
check("orders.csv", (PROJECT / "data" / "orders.csv").is_file())

if missing:
    print("NOT READY: " + ", ".join(missing))
    sys.exit(1)
print("READY")
