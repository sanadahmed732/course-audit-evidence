# FOR THE RECORDING ONLY. It holds the answers of the exercises, so do not give this file to learners.
# Puts the answers in daily-job, with one mistake that is there on purpose, and commits them. Run it from inside daily-job:
#   python ../camera_box.py 1   before page p18
#   python ../camera_box.py 2   before page q17
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "daily-job"

files = {
    # run_day.sh has no line for the folder out, on purpose: the report is lost with the container. Page p18 adds it as line 5.
    "1": {
        "run_day.sh": """# One day of the shop, in a container: bash run_day.sh 2026-12-02
export MSYS_NO_PATHCONV=1
docker run --rm -w /app -e DAY="$1" \\
  -v ./:/app:ro \\
  python:3.14.11-slim python day.py
""",
    },
    # Line 2 of prices/.dockerignore is wrong on purpose: env is not .env, so the key goes into the image. Page q17 repairs it.
    "2": {
        "prices/Dockerfile": """# The box of the prices. The libraries come before the code, so a change in the code is quick.
FROM python:3.14.11-slim
WORKDIR /app
COPY needs.txt .
RUN pip install --no-cache-dir -r needs.txt
COPY . .
CMD ["python", "prices.py"]
""",
        "prices/.dockerignore": """# What docker build never sees.
env
data
out
""",
    },
}
messages = {"1": "Run one day in a container", "2": "Put the prices in a box"}


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)


if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no daily-job here.")
    sys.exit(1)
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
