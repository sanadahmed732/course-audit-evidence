# Makes the folder of lecture thirty-four: two databases on your own PostgreSQL, the ready parts of a load in Python, and the task.
# It reads no folder of an earlier lecture, and it changes none. The programs take the host, the user and the password
# from ../../17/shop-db/pg.env, which you source in the window. There is no password in this file.
# All data is made up. Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

DATABASES = r"""-- Makes the two databases of lecture thirty-four, and starts both of them again: psql -d postgres -q -f databases.sql
-- payments_app is the source: the app of the shop writes in it. payments_house is the target, and it is empty.
\set ON_ERROR_STOP on
SET client_min_messages = warning;
DROP DATABASE IF EXISTS payments_app WITH (FORCE);
DROP DATABASE IF EXISTS payments_house WITH (FORCE);
CREATE DATABASE payments_app;
CREATE DATABASE payments_house;
\pset format unaligned
\pset tuples_only on
\c payments_app
\i app.sql
\i data.sql
SELECT 'payments_app    ' || count(*) || ' payments' FROM app.payments;
\c payments_house
\i house.sql
SELECT 'payments_house  ' || count(*) || ' payments' FROM house.payments;
"""

APP = """-- The tables of the source. The app made them, and an amount can be missing there.
CREATE SCHEMA app;
CREATE TABLE app.payments (
    payment_id integer PRIMARY KEY,
    order_id integer NOT NULL,
    paid_at timestamp NOT NULL,
    method text NOT NULL,
    amount numeric(10,2)
);
CREATE TABLE app.transfers (
    transfer_id integer PRIMARY KEY,
    sent_at timestamp NOT NULL,
    bank text NOT NULL,
    amount numeric(10,2),
    note text
);
"""

HOUSE = """-- The tables of the target. We made them, and they take no payment without an amount.
CREATE SCHEMA house;
CREATE TABLE house.payments (
    payment_id integer PRIMARY KEY,
    order_id integer NOT NULL,
    paid_at timestamp NOT NULL,
    method text NOT NULL,
    amount numeric(10,2) NOT NULL
);
CREATE TABLE house.transfers (
    transfer_id integer PRIMARY KEY,
    sent_at timestamp NOT NULL,
    bank text NOT NULL,
    amount numeric(10,2) NOT NULL,
    note text
);
"""

DATA = """-- The data of the source. It is made up.
INSERT INTO app.payments
SELECT n, 5000 + n, timestamp '2026-12-01 09:00' + n * interval '11 minutes',
       (ARRAY['cash', 'card', 'wallet'])[1 + n % 3], 20 + n * 37 % 400 + 0.5 * (n % 2)
FROM generate_series(1, 3000) AS n;
INSERT INTO app.transfers
SELECT n, timestamp '2026-12-01 12:00' + n * interval '25 minutes',
       (ARRAY['North Bank', 'River Bank', 'Old Town Bank'])[1 + n % 3], 500 + n * 91 % 7000 + 0.25 * (n % 4),
       CASE WHEN n % 50 = 0 THEN 'the branch didn''t sign' WHEN n % 7 = 0 THEN 'sent twice?' END
FROM generate_series(1, 1240) AS n;
"""

ENGINES = """# The two databases of this lecture. The host, the user and the password come from pg.env, so none of them is written here.
import logging

from sqlalchemy import create_engine

# When a list of rows is refused, psycopg also writes a line of its own. We print the reason ourselves, and once is enough.
logging.getLogger("psycopg").setLevel(logging.CRITICAL)
READ_ONLY = {"options": "-c default_transaction_read_only=on"}

source = create_engine(
    "postgresql+psycopg:///payments_app",
)
target = create_engine(
    "postgresql+psycopg:///payments_house",
)
"""

FIRST = """# Asks the source one question: python first.py
from sqlalchemy import text

from engines import source

COUNT = text("SELECT count(*) FROM app.payments")
"""

TOUCH = """# Tries to delete the payments of the source, and takes it back: python touch.py
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from engines import source

with source.connect() as connection:
    try:
        gone = connection.execute(text("DELETE FROM app.payments")).rowcount
        print(f"DELETED  {gone} payments of the source, and nobody stopped me")
    except DBAPIError as error:
        print("STOPPED  " + str(error.orig).splitlines()[0])
    connection.rollback()
"""

ASK = '''# How many payments with this method, and how much money: python ask.py cash
import sys

from sqlalchemy import text

from engines import source

method = sys.argv[1]
values = {}
QUESTION = f"""
SELECT count(*), coalesce(sum(amount), 0)
FROM app.payments
WHERE method = '{method}'
"""
with source.connect() as connection:
    count, money = connection.execute(text(QUESTION), values).one()
print(f"{count} payments  {money} pounds")
'''

RACE = '''# Writes the same 10000 rows in three ways, in a table that is gone at the end: python race.py
import time

from sqlalchemy import text

from engines import target

ROWS = [{"id": n, "name": f"row {n}"} for n in range(10000)]
WRITE = text("INSERT INTO race VALUES (:id, :name)")


def one_by_one(connection):
    for row in ROWS:
        connection.execute(WRITE, row)


def one_list(connection):
    connection.execute(WRITE, ROWS)


def copy(connection):
    with connection.connection.cursor() as cursor, cursor.copy("COPY race FROM STDIN") as lines:
        for row in ROWS:
            lines.write_row((row["id"], row["name"]))


with target.connect() as connection:
    connection.execute(text("CREATE TEMP TABLE race (id integer, name text)"))
    for name, way in (("one by one", one_by_one), ("one list", one_list), ("COPY", copy)):
        start = time.perf_counter()
        way(connection)
        print(f"{name:<11} {len(ROWS)} rows  {time.perf_counter() - start:6.2f} seconds")
'''

MOVE = """# Moves every payment from the source to the target, once: python move.py
import sys

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from engines import source, target

READ = text("SELECT payment_id, order_id, paid_at, method, amount FROM app.payments")
WRITE = text("INSERT INTO house.payments VALUES (:payment_id, :order_id, :paid_at, :method, :amount)")

with source.connect() as reading:
    rows = [dict(row) for row in reading.execute(READ).mappings()]
print(f"read      {len(rows)}")
try:
    with target.connect() as writing:
        print(f"written   {len(rows)}")
except DBAPIError as error:
    sys.exit("STOPPED   " + str(error.orig).splitlines()[0])
"""

COMPARE = """# Counts the payments and adds up the money on both sides: python compare.py
from sqlalchemy import text

from engines import source, target

sides = []
for name, engine, table in (("source", source, "app.payments"), ("target", target, "house.payments")):
    with engine.connect() as connection:
        count, money = connection.execute(text(f"SELECT count(*), coalesce(sum(amount), 0) FROM {table}")).one()
    print(f"{name}  {count:>5} payments  {money:>12} pounds")
    sides.append((count, money))
print("SAME" if sides[0] == sides[1] else "DIFFERENT")
"""

NIGHT = '''# Copies all the payments again each night, 1000 rows at a time: python night.py
import sys

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

READ = text("SELECT payment_id, order_id, paid_at, method, amount FROM app.payments ORDER BY payment_id")
EMPTY = text("TRUNCATE house.payments")
WRITE = text("INSERT INTO house.payments VALUES (:payment_id, :order_id, :paid_at, :method, :amount)")


def move(source, target):
    """Read from the first engine, write with the second one. It gives back how many rows it moved."""
    moved = 0
    with source.connect() as reading:
        result = reading.execute(READ, execution_options={"yield_per": 1000})
        with target.connect() as writing:
            writing.execute(EMPTY)
            for batch in result.mappings().partitions(1000):
                rows = [dict(row) for row in batch]
                moved += len(rows)
                print(f"written   {moved}")
    return moved


if __name__ == "__main__":
    from engines import source, target
    try:
        move(source, target)
    except DBAPIError as error:
        sys.exit("STOPPED   " + str(error.orig).splitlines()[0])
'''

PLAY = '''# Plays the app of the shop: it changes the source, as an app does all day.
#   python play.py bad    600 new payments, and payment 1500 loses its amount
#   python play.py fix    payment 1500 gets its amount back
import sys

from sqlalchemy import create_engine, text

app = create_engine("postgresql+psycopg:///payments_app")
NEW = text("""
INSERT INTO app.payments
SELECT last + n, 5000 + last + n, timestamp '2026-12-01 09:00' + (last + n) * interval '11 minutes', 'card', 100
FROM (SELECT max(payment_id) AS last FROM app.payments) AS old, generate_series(1, 600) AS n
""")
SPOIL = text("UPDATE app.payments SET amount = NULL WHERE payment_id = 1500")
REPAIR = text("UPDATE app.payments SET amount = 320 WHERE payment_id = 1500")

if sys.argv[1:] not in (["bad"], ["fix"]):
    sys.exit("STOPPED  type bad or fix after the name of this file")
with app.begin() as connection:
    if sys.argv[1] == "bad":
        connection.execute(NEW)
        connection.execute(SPOIL)
        print("the app   600 new payments, and payment 1500 lost its amount")
    else:
        connection.execute(REPAIR)
        print("the app   payment 1500 has its amount again")
'''

CONFTEST = '''# pytest reads this file by itself. A test that asks for "place" gets a new database, and the database is gone after the test.
from pathlib import Path

import pytest
from sqlalchemy import create_engine

ADMIN = create_engine("postgresql+psycopg:///postgres", isolation_level="AUTOCOMMIT")
DROP = "DROP DATABASE IF EXISTS payments_test WITH (FORCE)"


@pytest.fixture
def place():
    """One new database with the tables of both sides: the schema app and the schema house. Both of them are empty."""
    with ADMIN.connect() as admin:
        admin.exec_driver_sql(DROP)
        admin.exec_driver_sql("CREATE DATABASE payments_test")
    engine = create_engine("postgresql+psycopg:///payments_test")
    with engine.begin() as making:
        making.exec_driver_sql(Path("app.sql").read_text(encoding="utf-8"))
        making.exec_driver_sql(Path("house.sql").read_text(encoding="utf-8"))
    yield engine
    engine.dispose()
    with ADMIN.connect() as admin:
        admin.exec_driver_sql(DROP)
'''

TEST = '''# Tests night.py on a real database that is made for the test: python -m pytest
from datetime import datetime
from decimal import Decimal

from sqlalchemy import text

from night import move

ROWS = [
    (1, 501, datetime(2026, 12, 14, 10, 5), "cash", Decimal("45.50")),
    (2, 502, datetime(2026, 12, 14, 23, 59), "card", Decimal("80.00")),
    (3, 502, datetime(2026, 12, 15, 0, 0), "it's new", Decimal("0.25")),
]


def fill(place):
    """Put ROWS in the source."""
    names = ("payment_id", "order_id", "paid_at", "method", "amount")
    write = text("INSERT INTO app.payments VALUES (:payment_id, :order_id, :paid_at, :method, :amount)")
    with place.begin() as connection:
        connection.execute(write, [dict(zip(names, row)) for row in ROWS])


def read(place):
    """Everything that is in the target."""
    with place.connect() as connection:
        return [tuple(row) for row in connection.execute(text("SELECT * FROM house.payments ORDER BY payment_id"))]


def test_rows_arrive(place):
    fill(place)


def test_second_night(place):
    fill(place)
    move(place, place)
    move(place, place)
    assert read(place) == ROWS
'''

TRANSFERS = '''# Moves the transfers of the banks from the source to the target: python transfers.py
from sqlalchemy import text


def move(source, target):
    """Read from the first engine, write with the second one. It gives back how many rows it moved."""


if __name__ == "__main__":
    from engines import source, target
    print("moved", move(source, target))
'''

TASK = """# Shop payments: the task

Before anything else, in shop-payments, with the internet on. It brings three libraries, and it can take some minutes:
  git init -b main
  python -m venv .venv
  source .venv/Scripts/activate
  python -m pip install -r needs.txt
In each new window, type these two: source .venv/Scripts/activate and source ../../17/shop-db/pg.env

The banks send money too, and it is in app.transfers. You move it to house.transfers. Both tables have the same five columns:
transfer_id, sent_at, bank, amount and note. A note can be empty, and it can hold the sign ' as in: didn't

Your file is here already: transfers.py. Open it, write in it and save it. Write your code inside move(source, target).
source and target are two engines. Use the ones that move() gets, because the checker calls it with engines of its own.
move.py and night.py do the same work for the payments. Read them, and take from them what you need.

Part one: transfers.py
- Read all the rows of app.transfers from source. Only read there: a source can be read only.
- Write them in house.transfers with target. The values do not go inside the SQL text. They go beside it.
- Give the database one list of rows, and not one INSERT for each row.
- What you wrote has to stay after the program ends.
- return how many rows you moved.
- Run it: python transfers.py
  If you want to run it again, empty the target first: psql -d payments_house -c "TRUNCATE house.transfers"
- Commit everything in Git. Then ask the checker: python ../check_payments.py 1

Part two: transfers.py and test_transfers.py
- transfers.py runs each night now. It empties house.transfers, and then it writes all the rows again.
- When one row is refused, for example a transfer with no amount, nothing changes in the target: the rows of last night are still there.
  move() lets the error out. It does not hide it.
- Make a new file, test_transfers.py, beside transfers.py. Write one test or more, and use place, as test_night.py does.
  Put a few rows in app.transfers, call move(place, place), and compare every column of house.transfers with what you expect.
- Run it: python -m pytest test_transfers.py
- Commit everything in Git. Then ask the checker: python ../check_payments.py 2
  It runs your test with a good transfers.py and with broken ones. Your test has to fail with each broken one.
"""

if (HERE / "shop-payments").exists():
    print("STOPPED: shop-payments is already here. Nothing was changed.")
    sys.exit(1)

project = {"databases.sql": DATABASES, "app.sql": APP, "house.sql": HOUSE, "data.sql": DATA, "engines.py": ENGINES, "first.py": FIRST, "touch.py": TOUCH, "ask.py": ASK, "race.py": RACE,
           "move.py": MOVE, "compare.py": COMPARE, "night.py": NIGHT, "play.py": PLAY, "conftest.py": CONFTEST, "test_night.py": TEST, "transfers.py": TRANSFERS, "TASK.md": TASK,
           "needs.txt": "sqlalchemy>=2.0.44,<3\npsycopg[binary]>=3.2.11,<4\npytest>=8,<10\n", "pytest.ini": "[pytest]\naddopts = -q --tb=no -p no:cacheprovider\n",
           ".gitignore": ".venv/\n__pycache__/\n"}

(HERE / "shop-payments").mkdir()
for name, text in project.items():
    (HERE / "shop-payments" / name).write_text(text, encoding="ascii", newline="\n")

print("Made  : shop-payments")
print("Data  : made up")
