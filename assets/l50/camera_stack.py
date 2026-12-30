# FOR THE RECORDING ONLY. It holds the answers of the exercises, so do not give this file to learners.
# Puts the answers in shop-stack, with one mistake that is there on purpose, and commits them. Run it from inside shop-stack:
#   python ../camera_stack.py 1   before page p17
#   python ../camera_stack.py 2   before page q16
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-stack"

# The service report goes after load. Its PGPORT is wrong on purpose: 5433 is the port on the machine. Page p17 repairs it.
REPORT = """  report:
    build: .
    command: ["python", "report.py"]
    environment:
      PGHOST: db
      PGPORT: 5433
      PGDATABASE: shop
      PGUSER: postgres
      PGPASSWORD: ${POSTGRES_PASSWORD}
    depends_on:
      db:
        condition: service_healthy
    volumes:
      - ./out:/app/out

"""

# Line 9 is wrong on purpose: it is the place of PostgreSQL 17 and before. Page q16 repairs it.
STOCK = """# The stock of the shop, and the job that reads it.
services:
  db:
    image: postgres:18.7
    environment:
      POSTGRES_DB: stock
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?write it in .env}
    volumes:
      - stockdata:/var/lib/postgresql/data
      - ./init:/docker-entrypoint-initdb.d:ro
    healthcheck:
      test: ["CMD", "pg_isready", "-h", "127.0.0.1", "-U", "postgres", "-d", "stock"]
      interval: 2s
      retries: 30

  low:
    build: .
    environment:
      PGHOST: db
      PGDATABASE: stock
      PGUSER: postgres
      PGPASSWORD: ${POSTGRES_PASSWORD}
    depends_on:
      db:
        condition: service_healthy
    volumes:
      - ./out:/app/out

volumes:
  stockdata:
"""
messages = {"1": "Give the report a service", "2": "Write the stack of the stock"}


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)


if len(sys.argv) != 2 or sys.argv[1] not in messages:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not (PROJECT / "compose.yaml").is_file():
    print("STOPPED: there is no compose.yaml in shop-stack. The pages before this one make it.")
    sys.exit(1)
if sys.argv[1] == "1":
    path = PROJECT / "compose.yaml"
    text = path.read_text(encoding="ascii")
    if text.count("\nvolumes:\n") != 1 or "\n  report:\n" in text:
        print("STOPPED: compose.yaml is not as page p14 leaves it. Nothing was changed.")
        sys.exit(1)
    path.write_text(text.replace("\nvolumes:\n", "\n" + REPORT + "volumes:\n"), encoding="ascii", newline="\n")
else:
    (PROJECT / "stock" / "compose.yaml").write_text(STOCK, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
