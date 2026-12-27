# Makes the folder of lecture forty-nine: small jobs of the shop that run in Docker, and the task.
# It reads no folder of an earlier lecture, and it changes none. It needs no library, and it starts no container.
# The key in the .env files is not a real key. All data is made up (seed 2027). Screen output is ASCII only.
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE / "daily-job"

IGNORE = """.env
out/*
!out/.gitkeep
prices/out/*
!prices/out/.gitkeep
__pycache__/
"""

ATTRIBUTES = """# bash stops at Windows line endings, so the scripts and the box files keep LF.
*.sh text eol=lf
Dockerfile text eol=lf
.dockerignore text eol=lf
"""

RUN_DAY = """# One day of the shop, in a container: bash run_day.sh 2026-12-02
export MSYS_NO_PATHCONV=1
"""

ENV = """# Practice only. This key is made up, and no program accepts it.
SHOP_KEY=not-a-real-key-49
"""

ENV_EXAMPLE = """# Copy this file, name the copy .env, and write your own key.
SHOP_KEY=
"""

HELLO = '''# Says where it runs: python hello.py
import os
import platform

print("Hello from", platform.system())
print("Python", platform.python_version())
print("Shop :", os.environ.get("SHOP", "(nobody said)"))
'''

CLOCK = '''# Works until somebody stops it: python clock.py
# docker stop sends SIGTERM first. This program hears it, says goodbye and ends.
import signal
import sys
import time


def stop(*_):
    print("clock stopped cleanly", flush=True)
    sys.exit(0)


signal.signal(signal.SIGTERM, stop)
tick = 0
while True:
    tick += 1
    print("tick", tick, flush=True)
    time.sleep(1)
'''

DAY = '''# The orders of one day, with no library at all. It takes the day from DAY, and it writes one file in /out.
# It ends with 0 when all is well, with 1 when the day has no orders, and with 2 when nobody said which day.
import csv
import os
import sys
from pathlib import Path

day = os.environ.get("DAY", "")
if not day:
    print("STOPPED: DAY is empty.")
    sys.exit(2)
with open("data/orders.csv", encoding="ascii", newline="") as file:
    amounts = [float(row["amount"]) for row in csv.DictReader(file) if row["day"] == day]
if not amounts:
    print(f"STOPPED: no orders on {day}.")
    sys.exit(1)
text = f"day    : {day}\\norders : {len(amounts)}\\nmoney  : {sum(amounts):.2f} pounds\\n"
path = Path("/out", f"{day}.txt")
path.parent.mkdir(exist_ok=True)
path.write_text(text, encoding="ascii")
print(text, end="")
print("wrote  :", path)
'''

JOB = '''# The daily job of the shop, with DuckDB. It takes the day from DAY, and it writes one file in out/.
# It ends with 0 when all is well, with 1 when the day has no orders, and with 2 when nobody said which day.
import os
import sys
from pathlib import Path

import duckdb

TITLE = "Daily report"

day = os.environ.get("DAY", "")
if not day:
    print("STOPPED: DAY is empty.")
    sys.exit(2)
rows = duckdb.execute("SELECT product, count(*), sum(amount) FROM read_csv('data/orders.csv') WHERE day = CAST(? AS DATE) GROUP BY product ORDER BY product", [day]).fetchall()
if not rows:
    print(f"STOPPED: no orders on {day}.")
    sys.exit(1)
for folder in ("out", "state"):
    Path(folder).mkdir(exist_ok=True)
lines = ["product,orders,money"] + [f"{product},{orders},{money:.2f}" for product, orders, money in rows]
Path("out", f"{day}.csv").write_text("\\n".join(lines) + "\\n", encoding="ascii")
with duckdb.connect("state/history.duckdb") as history:
    history.execute("CREATE TABLE IF NOT EXISTS runs (day DATE, ran_at TIMESTAMP)")
    history.execute("INSERT INTO runs VALUES (?, now())", [day])
    runs = history.execute("SELECT count(*) FROM runs").fetchone()[0]
print(TITLE)
print("day    :", day)
print("orders :", sum(row[1] for row in rows))
print("money  :", f"{sum(row[2] for row in rows):.2f} pounds")
print("key    :", "set" if os.environ.get("SHOP_KEY") else "not set")
print("runs   :", runs)
'''

DOCKERFILE = """# The box of the daily job, from top to bottom. pip keeps no extra files here, and it draws no bar.
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir --progress-bar off -r needs.txt
"""

DOCKERIGNORE = """# What docker build never sees.
.git
data
out
later
prices
"""

NIGHT = """# One night of the shop, in its box: bash night.sh 2026-12-02
# The job ends with a number, and this script ends with the same number.
export MSYS_NO_PATHCONV=1
docker run --rm --env-file .env -e DAY="$1" \\
  -v ./data:/app/data:ro -v ./out:/app/out -v job-state:/app/state \\
  daily-job:3
"""

PRICES = '''# The prices of the suppliers, with DuckDB: the cheapest one for each product.
# It ends with 0 when all is well, and with 2 when there is no file of prices.
import sys
from pathlib import Path

import duckdb

if not Path("data/prices.csv").is_file():
    print("STOPPED: there is no data/prices.csv here.")
    sys.exit(2)
rows = duckdb.execute("SELECT product, arg_min(supplier, price), min(price) FROM read_csv('data/prices.csv') GROUP BY product ORDER BY product").fetchall()
Path("out").mkdir(exist_ok=True)
lines = ["product,supplier,price"] + [f"{product},{supplier},{price:.2f}" for product, supplier, price in rows]
Path("out/cheapest.csv").write_text("\\n".join(lines) + "\\n", encoding="ascii")
print("products :", len(rows))
'''

TASK = """# Jobs in a box: the task
Before anything else, with the internet on :
  Docker Desktop is installed, and it is running
  docker pull python:3.14.11-slim
  git init -b main
In every new window, in daily-job, type this first. Git Bash changes paths like /app, and this stops it :
  export MSYS_NO_PATHCONV=1

## Part one: one command for one day
run_day.sh : bash run_day.sh 2026-12-02 runs day.py in a container of python:3.14.11-slim.
  The file is here with its first two lines. Write the rest in it, and make no new file :
  a new file in VS Code can get Windows line endings, CRLF, and bash stops at them.
  This folder is /app in the container, and the container can only read it.
  The folder out is /out in the container, so the report stays on your machine.
  The day comes from the first word after the name of the script. In the script it is "$1"
  The container is removed when it ends.
Then : bash run_day.sh 2026-12-02, bash run_day.sh 2026-12-03, commit, python ../check_box.py 1

## Part two: a box for the prices
In the folder prices there is a second job: prices.py, with its needs.txt.
1. prices/Dockerfile : from python:3.14.11-slim. The code is in /app, and docker run starts prices.py with no more words.
   A change in prices.py does not install the libraries again.
2. prices/.dockerignore : .env, data and out are never in the image.
Then, in prices : docker build -t prices:1 .
  docker run --rm -v ./data:/app/data:ro -v ./out:/app/out prices:1
Then : commit, and in daily-job python ../check_box.py 2

## At the end
docker ps -a shows what is left. docker system df shows how much room Docker takes.
docker container prune and docker image prune throw away what nobody uses. Read what they ask before you say y.
"""


def orders():
    """Orders of eight days. 9 December has none, on purpose."""
    numbers = random.Random(2027)
    prices = {"Tea 250 g": 45.5, "Rice 5 kg": 210.0, "Oil 1 L": 80.0, "Sugar 1 kg": 38.5}
    rows = ["order_id,day,product,amount"]
    for number in range(1, 121):
        product = numbers.choice(list(prices))
        rows.append(f"{number},2026-12-0{numbers.randrange(1, 9)},{product},{prices[product] * numbers.randrange(1, 5):.2f}")
    return "\n".join(rows) + "\n"


def supplier_prices():
    numbers = random.Random(2028)
    rows = ["supplier,product,price"]
    for supplier in ("Nile", "Delta", "Canal"):
        rows += [f"{supplier},{product},{base + numbers.randrange(-20, 21) / 10:.2f}" for product, base in (("Tea 250 g", 40), ("Rice 5 kg", 190), ("Oil 1 L", 72), ("Sugar 1 kg", 34))]
    return "\n".join(rows) + "\n"


files = {
    "TASK.md": TASK, ".gitignore": IGNORE, ".gitattributes": ATTRIBUTES, ".env": ENV, ".env.example": ENV_EXAMPLE,
    "hello.py": HELLO, "clock.py": CLOCK, "day.py": DAY, "job.py": JOB, "needs.txt": "duckdb==2.0.1\n", "night.sh": NIGHT, "run_day.sh": RUN_DAY,
    "data/orders.csv": orders(), "out/.gitkeep": "",
    "later/Dockerfile": DOCKERFILE, "later/dockerignore": DOCKERIGNORE,
    "prices/prices.py": PRICES, "prices/needs.txt": "duckdb==2.0.1\n", "prices/.env": ENV, "prices/data/prices.csv": supplier_prices(), "prices/out/.gitkeep": "",
}

if PROJECT.exists():
    print("STOPPED: daily-job is already here. Nothing was changed.")
    sys.exit(1)
for name, text in files.items():
    path = PROJECT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")
print("Made  : daily-job")
print("Data  : made up, seed 2027")
