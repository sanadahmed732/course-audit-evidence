# Makes the folder of lecture fifty: a database and its jobs that run together with docker compose, and the task.
# It reads no folder of an earlier lecture, and it changes none. It needs no library, and it starts no container.
# The password in the .env files is the one of the course, and it is not a real password. All data is made up (seed 2027). Screen output is ASCII only.
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE / "shop-stack"

IGNORE = """*.env
out/*
!out/.gitkeep
stock/out/*
!stock/out/.gitkeep
__pycache__/
"""

ATTRIBUTES = """# bash stops at Windows line endings, so the scripts and the box files keep LF.
*.sh text eol=lf
*.sql text eol=lf
*.yaml text eol=lf
Dockerfile text eol=lf
.dockerignore text eol=lf
"""

ENV = """# Practice only. This password is made up, and no real database has it.
POSTGRES_PASSWORD=not-a-real-password
"""

ENV_EXAMPLE = """# Copy this file, name the copy .env, and write your own password.
POSTGRES_PASSWORD=
"""

PG_ENV = """# How to reach the database of the box from this machine. The port is 5433. The PostgreSQL of lecture seventeen has 5432.
export PATH="$PATH:/c/Program Files/PostgreSQL/18/bin"
export PGHOST=127.0.0.1
export PGPORT=5433
export PGUSER=postgres
export PGPASSWORD='not-a-real-password'
export PGDATABASE=shop
"""

COMPOSE = """# The database of the shop, and the jobs that use it. docker compose reads this file.
services:
  db:
    environment:
      POSTGRES_DB: shop
    volumes:
      - pgdata:/var/lib/postgresql
    healthcheck:
      test: ["CMD", "pg_isready", "-h", "127.0.0.1", "-U", "postgres", "-d", "shop"]
      interval: 2s
      retries: 30

  load:
    build: .
    environment:
      PGHOST: localhost
      PGDATABASE: shop
      PGUSER: postgres
      PGPASSWORD: ${POSTGRES_PASSWORD}
    depends_on:
      - db
    volumes:
      - ./data:/app/data:ro

volumes:
  pgdata:
"""

DOCKERFILE = """# The box of the jobs. docker run starts load.py, and compose can start another one.
FROM python:3.14.11-slim
WORKDIR /app
COPY needs.txt .
RUN pip install --no-cache-dir --progress-bar off -r needs.txt
COPY *.py .
CMD ["python", "@FIRST@"]
"""

DOCKERIGNORE = """# What docker build never sees.
.git
*.env
data
out
"""

CONNECT = '''try:
    db = psycopg.connect(connect_timeout=5)
except psycopg.OperationalError as problem:
    print(f"STOPPED: no database at {os.environ.get('PGHOST', '(nobody said)')}, port {os.environ.get('PGPORT', '5432')}.")
    print("Reason :", str(problem).splitlines()[0].split(": ")[-1].strip()[:100])
    sys.exit(1)
'''

LOAD = '''# Puts data/orders.csv in the table orders. It can run again: an order that is there is not added again.
# psycopg reads where the database is from PGHOST, PGPORT, PGDATABASE, PGUSER and PGPASSWORD.
import csv
import os
import sys

import psycopg

TITLE = "Load"

''' + CONNECT + '''with open("data/orders.csv", encoding="ascii", newline="") as file:
    rows = [tuple(row.values()) for row in csv.DictReader(file)]
with db:
    db.execute("CREATE TABLE IF NOT EXISTS orders (order_id integer PRIMARY KEY, day date NOT NULL, product text NOT NULL, amount numeric(10, 2) NOT NULL)")
    before = db.execute("SELECT count(*) FROM orders").fetchone()[0]
    db.cursor().executemany("INSERT INTO orders VALUES (%s, %s, %s, %s) ON CONFLICT (order_id) DO NOTHING", rows)
    after = db.execute("SELECT count(*) FROM orders").fetchone()[0]
print(TITLE)
print("in the file  :", len(rows))
print("added        :", after - before)
print("in the table :", after)
'''

REPORT = '''# The money of each product, from the table orders to out/report.csv.
# psycopg reads where the database is from PGHOST, PGPORT, PGDATABASE, PGUSER and PGPASSWORD.
import os
import sys
from pathlib import Path

import psycopg

''' + CONNECT + '''try:
    rows = db.execute("SELECT product, count(*), sum(amount) FROM orders GROUP BY product ORDER BY product").fetchall()
except psycopg.errors.UndefinedTable:
    print("STOPPED: there is no table orders. Run load first.")
    sys.exit(1)
Path("out").mkdir(exist_ok=True)
Path("out/report.csv").write_text("product,orders,money\\n" + "".join(f"{product},{orders},{money}\\n" for product, orders, money in rows), encoding="ascii")
print("Report")
print("products :", len(rows))
print("money    :", sum(row[2] for row in rows), "pounds")
'''

PRODUCTS = """-- PostgreSQL runs this file one time: when the volume is empty.
CREATE TABLE products (product text PRIMARY KEY, shelf text NOT NULL);
INSERT INTO products VALUES ('Tea 250 g', 'A1'), ('Rice 5 kg', 'B2'), ('Oil 1 L', 'B3'), ('Sugar 1 kg', 'A2');
"""

NIGHT = """# One night of the shop: bash night.sh
# It stops at the first job that fails. At the end the containers go, and the volume stays.
set -e
trap "docker compose --progress quiet down" EXIT
docker compose --progress quiet run --rm load
docker compose --progress quiet run --rm report
"""

LOW = '''# The products that are nearly finished, from the table stock to out/low.csv.
# psycopg reads where the database is from PGHOST, PGPORT, PGDATABASE, PGUSER and PGPASSWORD.
import os
import sys
from pathlib import Path

import psycopg

''' + CONNECT + '''rows = db.execute("SELECT product, quantity FROM stock WHERE quantity < 10 ORDER BY product").fetchall()
Path("out").mkdir(exist_ok=True)
Path("out/low.csv").write_text("product,quantity\\n" + "".join(f"{product},{quantity}\\n" for product, quantity in rows), encoding="ascii")
print("nearly finished :", len(rows))
'''

STOCK = """-- PostgreSQL runs this file one time: when the volume is empty.
CREATE TABLE stock (product text PRIMARY KEY, quantity integer NOT NULL);
INSERT INTO stock VALUES ('Tea 250 g', 4), ('Rice 5 kg', 31), ('Oil 1 L', 7), ('Sugar 1 kg', 58);
"""

TASK = """# A database and its jobs: the task
Before anything else, with the internet on :
  Docker Desktop is running
  docker pull postgres:18.7
  docker pull python:3.14.11-slim
  git init -b main

## Part one: the report
report.py is in the image already. Give it a service with the name report, in compose.yaml :
1. The image is the one of load. The command is python report.py
2. It knows where the database is, as load does. The password comes from .env, and it is not written in compose.yaml.
3. It starts when the database is healthy.
4. /app/out in the container is the folder out on your machine.
Then : docker compose run --rm load, docker compose run --rm report, cat out/report.csv
Then : commit, and python ../check_stack.py 1

## Part two: the stock
The folder stock has a job, low.py, with its Dockerfile, and a file for the database, init/stock.sql.
Write stock/compose.yaml from an empty file, with two services :
1. db  : postgres:18.7, and its database has the name stock. It runs init/stock.sql the first time.
         Its data stays after docker compose down. No port of it is open on your machine.
         With no POSTGRES_PASSWORD in .env, docker compose stops and says so.
2. low : its image comes from stock/Dockerfile. It starts when db is healthy, and out/low.csv is on your machine.
Then, in stock : docker compose run --rm low, cat out/low.csv, docker compose down
Then : commit, and in shop-stack python ../check_stack.py 2

## At the end
docker compose down, in each of the two folders. The volumes stay.
docker compose down -v throws the data away too. Type it only when you can bring the data back.
"""


def orders():
    numbers = random.Random(2027)
    prices = {"Tea 250 g": 45.5, "Rice 5 kg": 210.0, "Oil 1 L": 80.0, "Sugar 1 kg": 38.5}
    rows = ["order_id,day,product,amount"]
    for number in range(1, 121):
        product = numbers.choice(list(prices))
        rows.append(f"{number},2026-12-0{numbers.randrange(1, 9)},{product},{prices[product] * numbers.randrange(1, 5):.2f}")
    return "\n".join(rows) + "\n"


NEEDS = "psycopg[binary]==3.3.11\n"
files = {
    "TASK.md": TASK, ".gitignore": IGNORE, ".gitattributes": ATTRIBUTES, ".env": ENV, ".env.example": ENV_EXAMPLE, "pg.env": PG_ENV,
    "Dockerfile": DOCKERFILE.replace("@FIRST@", "load.py"), ".dockerignore": DOCKERIGNORE, "needs.txt": NEEDS, "load.py": LOAD, "report.py": REPORT, "night.sh": NIGHT,
    "data/orders.csv": orders(), "init/products.sql": PRODUCTS, "out/.gitkeep": "", "later/compose.yaml": COMPOSE,
    "stock/low.py": LOW, "stock/needs.txt": NEEDS, "stock/Dockerfile": DOCKERFILE.replace("@FIRST@", "low.py").replace("load.py, and compose can start another one", "low.py"),
    "stock/.dockerignore": DOCKERIGNORE, "stock/.env": ENV, "stock/.env.example": ENV_EXAMPLE, "stock/init/stock.sql": STOCK, "stock/out/.gitkeep": "",
}

if PROJECT.exists():
    print("STOPPED: shop-stack is already here. Nothing was changed.")
    sys.exit(1)
for name, text in files.items():
    path = PROJECT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")
print("Made  : shop-stack")
print("Data  : made up, seed 2027")
