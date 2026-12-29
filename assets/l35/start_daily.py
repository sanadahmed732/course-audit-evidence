# Makes the folder of lecture thirty-five: a load that runs for one day at a time, two databases on your own PostgreSQL, and the task.
# It reads no folder of an earlier lecture, and it changes none. The programs take the host, the user and the password
# from ../../17/shop-db/pg.env, which you source in the window. There is no password in this file.
# All data is made up. Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

DATABASES = r"""-- Makes the two databases of lecture thirty-five, and starts both of them again: psql -d postgres -q -f databases.sql
-- daily_app is the source: the payment company writes its messages in it. daily_house is the target, and it is empty.
\set ON_ERROR_STOP on
SET client_min_messages = warning;
DROP DATABASE IF EXISTS daily_app WITH (FORCE);
DROP DATABASE IF EXISTS daily_house WITH (FORCE);
CREATE DATABASE daily_app;
CREATE DATABASE daily_house;
\pset format unaligned
\pset tuples_only on
\c daily_app
\i app.sql
\i data.sql
SELECT 'daily_app    ' || count(*) || ' messages, ' || count(DISTINCT sent_at::date) || ' days' FROM app.messages;
\c daily_house
\i house.sql
SELECT 'daily_house  ' || count(*) || ' payments' FROM house.payments;
"""

APP = """-- The tables of the source. The payment company sends one message for each payment, and sometimes more than one.
-- number grows with each message, so the biggest number is the newest message. An amount can be missing.
CREATE SCHEMA app;
CREATE TABLE app.messages (
    number integer PRIMARY KEY,
    payment_id integer NOT NULL,
    paid_at timestamp NOT NULL,
    sent_at timestamp NOT NULL,
    amount numeric(10,2)
);
CREATE TABLE app.refund_messages (
    number integer PRIMARY KEY,
    refund_id integer NOT NULL,
    refunded_at timestamp NOT NULL,
    sent_at timestamp NOT NULL,
    amount numeric(10,2),
    reason text
);
"""

HOUSE = """-- The tables of the target. An amount cannot be missing here.
CREATE SCHEMA house;
CREATE TABLE house.payments (
    payment_id integer,
    number integer NOT NULL,
    paid_at timestamp NOT NULL,
    amount numeric(10,2) NOT NULL
);
CREATE TABLE house.days (
    day date PRIMARY KEY,
    payments integer NOT NULL,
    money numeric(12,2) NOT NULL
);
CREATE TABLE house.refunds (
    refund_id integer PRIMARY KEY,
    number integer NOT NULL,
    refunded_at timestamp NOT NULL,
    amount numeric(10,2) NOT NULL,
    reason text
);
CREATE TABLE house.refund_days (
    day date PRIMARY KEY,
    refunds integer NOT NULL,
    money numeric(12,2) NOT NULL
);
"""

DATA = """-- The data of the source: 1 to 16 December 2026. It is made up.
-- The company sends some messages twice, and some of them again with a new amount. On 16 December, six old payments arrive late.
INSERT INTO app.messages
SELECT row_number() OVER (ORDER BY sent_at, payment_id), payment_id, paid_at, sent_at, amount
FROM (
    SELECT n AS payment_id, paid_at, paid_at + interval '1 minute' AS sent_at, CASE WHEN n <> 3111 THEN amount END AS amount
    FROM (SELECT n, timestamp '2026-12-01 09:00' + (n - 1) / 380 * interval '1 day' + (n - 1) % 380 * interval '2 minutes' AS paid_at, 20 + n * 37 % 400 + 0.5 * (n % 2) AS amount
          FROM generate_series(1, 6080) AS n) AS paid
    UNION ALL
    SELECT n, timestamp '2026-12-01 09:00' + (n - 1) / 380 * interval '1 day' + (n - 1) % 380 * interval '2 minutes',
           timestamp '2026-12-01 09:06' + (n - 1) / 380 * interval '1 day' + (n - 1) % 380 * interval '2 minutes',
           20 + n * 37 % 400 - CASE WHEN n % 100 = 0 THEN 5 ELSE 0 END
    FROM generate_series(20, 6080, 20) AS n
    UNION ALL
    SELECT 9000 + n, timestamp '2026-12-13 21:40' + n * interval '1 minute', timestamp '2026-12-16 08:00' + n * interval '1 minute', 50 FROM generate_series(1, 6) AS n
    UNION ALL
    SELECT 5207, timestamp '2026-12-14 17:52', timestamp '2026-12-16 08:30', 60
) AS sent;
INSERT INTO app.refund_messages
SELECT row_number() OVER (ORDER BY sent_at, refund_id), refund_id, refunded_at, sent_at, amount, reason
FROM (
    SELECT n AS refund_id, timestamp '2026-12-01 10:00' + (n - 1) / 20 * interval '1 day' + (n - 1) % 20 * interval '20 minutes' AS refunded_at,
           timestamp '2026-12-01 10:02' + (n - 1) / 20 * interval '1 day' + (n - 1) % 20 * interval '20 minutes' AS sent_at,
           CASE WHEN n <> 113 THEN 15 + n * 23 % 200 END AS amount, (ARRAY['broken', 'late', NULL])[1 + n % 3] AS reason
    FROM generate_series(1, 320) AS n
    UNION ALL
    SELECT n, timestamp '2026-12-01 10:00' + (n - 1) / 20 * interval '1 day' + (n - 1) % 20 * interval '20 minutes',
           timestamp '2026-12-01 10:09' + (n - 1) / 20 * interval '1 day' + (n - 1) % 20 * interval '20 minutes',
           10 + n * 23 % 200, 'the shop''s mistake'
    FROM generate_series(8, 320, 8) AS n
    UNION ALL
    SELECT n, timestamp '2026-12-01 10:00' + (n - 1) / 20 * interval '1 day' + (n - 1) % 20 * interval '20 minutes', timestamp '2026-12-16 18:00' + n * interval '1 minute', 7, 'paid in part'
    FROM generate_series(203, 283, 40) AS n
    UNION ALL
    SELECT 1000 + n, timestamp '2026-12-12 19:00' + n * interval '1 minute', timestamp '2026-12-16 19:00' + n * interval '1 minute', 30, NULL FROM generate_series(1, 4) AS n
) AS sent;
"""

ENGINES = """# The two databases of this lecture. The host, the user and the password come from pg.env, so none of them is written here.
import logging

from sqlalchemy import create_engine

# When a list of rows is refused, psycopg also writes a line of its own. We print the reason ourselves, and once is enough.
logging.getLogger("psycopg").setLevel(logging.CRITICAL)
source = create_engine("postgresql+psycopg:///daily_app", connect_args={"options": "-c default_transaction_read_only=on"})
target = create_engine("postgresql+psycopg:///daily_house")


def reason(error):
    \"\"\"The first line of what the database said.\"\"\"
    return str(error.orig).splitlines()[0]
"""

LOAD = '''# Loads the messages that arrived on one day: python load.py 2026-12-14
import sys
from datetime import date

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from engines import reason, source, target

READ = text("""
SELECT
    number, payment_id, paid_at, amount
FROM app.messages
WHERE sent_at::date = :day
ORDER BY payment_id, number DESC
""")
WRITE = text("""
INSERT INTO house.payments VALUES (:payment_id, :number, :paid_at, :amount)
""")


def load(day, reading, writing):
    """Read the messages of one day, and write them. It gives back the rows."""
    rows = [dict(row) for row in reading.execute(READ, {"day": day}).mappings()]
    if rows:
        writing.execute(WRITE, rows)
    return rows


if __name__ == "__main__":
    day = date.fromisoformat(sys.argv[1])
    try:
        with source.connect() as reading, target.begin() as writing:
            rows = load(day, reading, writing)
        print(f"{day}  loaded {len(rows)}")
    except DBAPIError as error:
        sys.exit(f"{day}  STOPPED  {reason(error)}")
'''

COUNT = """# Counts the rows of the target, and the different payments in them: python count.py
from sqlalchemy import text

from engines import target

with target.connect() as connection:
    rows, payments, money = connection.execute(text("SELECT count(*), count(DISTINCT payment_id), sum(amount) FROM house.payments")).one()
print(f"rows      {rows}")
print(f"payments  {payments}")
print(f"money     {money}")
"""

TOTAL = '''# Writes the total of one day in house.days: python total.py 2026-12-14
import sys
from datetime import date

from sqlalchemy import text

from engines import target

TOTAL = text("""
INSERT INTO house.days
SELECT paid_at::date, count(*), sum(amount)
FROM house.payments
WHERE paid_at::date = :day
GROUP BY paid_at::date
ON CONFLICT (day) DO UPDATE
SET money = house.days.money + EXCLUDED.money,
    payments = EXCLUDED.payments
""")


def total(day, writing):
    """Count the payments of one day in the target, and write the total."""
    writing.execute(TOTAL, {"day": day})


if __name__ == "__main__":
    day = date.fromisoformat(sys.argv[1])
    with target.begin() as writing:
        total(day, writing)
        payments, money = writing.execute(text("SELECT payments, money FROM house.days WHERE day = :day"), {"day": day}).one()
    print(f"{day}  {payments} payments  {money} pounds")
'''

NIGHT = '''# Runs one day, both steps of it, and tries again when the connection breaks: python night.py 2026-12-15
import sys
import time
from datetime import date

from sqlalchemy.exc import DBAPIError, OperationalError

from engines import reason, source, target
from load import load
from total import total


def one_day(day):
    """The payments and the total in one transaction: both of them, or nothing. It gives back how many payments."""
    with source.connect() as reading, target.begin() as writing:
        rows = load(day, reading, writing)
        touched = {row["paid_at"].date() for row in rows}  # the days that these payments belong to
        total(day, writing)
    return len(rows)


def patient(day):
    """Up to five tries, and only for a broken connection. Any other error goes out at once."""
    for turn in range(5):
        try:
            return one_day(day)
        except OperationalError as error:
            if turn == 4:
                raise
            print(f"{day}  try {turn + 1} failed. Wait {wait} seconds", flush=True)


if __name__ == "__main__":
    day = date.fromisoformat(sys.argv[1])
    try:
        print(f"{day}  loaded {patient(day)}")
    except DBAPIError as error:
        sys.exit(f"{day}  STOPPED  {reason(error)}")
'''

BACKFILL = '''# Runs many old days, one after the other: python backfill.py 2026-12-01 2026-12-13
import sys
from datetime import date, timedelta

from sqlalchemy.exc import DBAPIError

from engines import reason
from night import patient

day, last = date.fromisoformat(sys.argv[1]), date.fromisoformat(sys.argv[2])
failed = []
while day <= last:
    try:
        print(f"{day}  loaded {patient(day)}", flush=True)
    except DBAPIError as error:
        print(f"{day}  FAILED  {reason(error)}", flush=True)
        sys.exit(1)
    day += timedelta(days=1)
if failed:
    sys.exit("NOT DONE  " + ", ".join(str(day) for day in failed))
print("DONE")
'''

COMPARE = '''# Works out the total of each day from the source, and compares it with house.days: python compare.py
from sqlalchemy import text

from engines import source, target

TRUTH = text("""
SELECT paid_at::date, count(*), sum(amount)
FROM (SELECT DISTINCT ON (payment_id) * FROM app.messages ORDER BY payment_id, number DESC) AS newest
GROUP BY paid_at::date
""")
with source.connect() as connection:
    right = {day: (count, money) for day, count, money in connection.execute(TRUTH)}
with target.connect() as connection:
    ours = {day: (count, money) for day, count, money in connection.execute(text("SELECT day, payments, money FROM house.days"))}
for day in sorted(right | ours):
    if right.get(day) != ours.get(day):
        for name, side in (("source", right), ("target", ours)):
            count, money = side.get(day, (0, 0))
            print(f"{day}  {name}  {count} payments  {money} pounds")
print(f"{len(right)} days  " + ("SAME" if right == ours else "DIFFERENT"))
'''

LOOK = """# Shows one payment as it is in the target: python look.py 5207
import sys

from sqlalchemy import text

from engines import target

with target.connect() as connection:
    row = connection.execute(text("SELECT * FROM house.payments WHERE payment_id = :id"), {"id": int(sys.argv[1])}).one()
print(f"payment {row.payment_id}  {row.amount} pounds  from message {row.number}")
"""

REPAIR = """# Plays the payment company: it repairs the message of 9 December that has no amount: python repair.py
from sqlalchemy import create_engine, text

company = create_engine("postgresql+psycopg:///daily_app")
with company.begin() as connection:
    connection.execute(text("UPDATE app.messages SET amount = 140 WHERE payment_id = 3111 AND amount IS NULL"))
print("the company repaired payment 3111")
"""

TROUBLE = '''# For the practice only. It breaks the connection of the next tries, as a bad network does: python trouble.py 3
import sys

from engines import target

TIMES = int(sys.argv[1])
with target.begin() as connection:
    connection.exec_driver_sql(f"""
    CREATE SCHEMA IF NOT EXISTS practice;
    DROP SEQUENCE IF EXISTS practice.tries;
    CREATE SEQUENCE practice.tries;
    CREATE OR REPLACE FUNCTION practice.cut() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
        IF nextval('practice.tries') <= {TIMES} THEN
            PERFORM pg_terminate_backend(pg_backend_pid());
            PERFORM pg_sleep(1);
        END IF;
        RETURN NULL;
    END $$;
    CREATE OR REPLACE TRIGGER cut BEFORE INSERT ON house.payments FOR EACH STATEMENT EXECUTE FUNCTION practice.cut();
    """)
print(f"the next {TIMES} tries lose their connection")
'''

REFUNDS = '''# Loads the refunds that arrived on one day: python refunds.py 2026-12-14
import sys
from datetime import date

from sqlalchemy import text


def one_day(day, source, target):
    """Load the refund messages that arrived on this day. It gives back how many refunds."""


if __name__ == "__main__":
    from engines import source, target
    print("refunds", one_day(date.fromisoformat(sys.argv[1]), source, target))
'''

TASK = """# Shop daily: the task

Before anything else, in shop-daily, with the internet on. It brings two libraries, and it can take some minutes:
  git init -b main
  python -m venv .venv
  source .venv/Scripts/activate
  python -m pip install -r needs.txt
In each new window, type these two: source .venv/Scripts/activate and source ../../17/shop-db/pg.env

The company sends refunds too, and they are in app.refund_messages: number, refund_id, refunded_at, sent_at, amount, reason.
You load them in house.refunds: refund_id, number, refunded_at, amount, reason. refund_id is its key.
The same refund can come in many messages. The one with the biggest number is the newest, and it is the right one. refunded_at never changes.

Your file is here already: refunds.py. Open it, write in it and save it. source and target are two engines.
Use the ones that your functions get, because the checker calls them with engines of its own. The source can be read only.
load.py, total.py, night.py and backfill.py do the same work for the payments. Read them, and take from them what you need.

Part one: one_day(day, source, target) in refunds.py
- Read the messages that arrived on this day: sent_at, and not refunded_at, and not the date of today.
- Two messages of one refund on the same day: write only the newest one.
- Run the same day twice, and the target is the same as after once: no refund more, and none less.
- A newer message on a later day changes the refund that is there: its number, its amount and its reason.
- return how many refunds the day had.
- Run it: python refunds.py 2026-12-14
- Commit everything in Git. Then ask the checker: python ../check_daily.py 1

Part two: the same file
- Run an old day again, and a newer refund stays as it is. The old message does not win.
- After each day, house.refund_days is right: day, refunds and money, for each day of refunded_at that this load touched.
  A refund can arrive days late, and then the total of its old day has to change too.
- The refunds and the totals are in one transaction. When one row is refused, for example a refund with no amount, nothing of that day stays.
- When the connection breaks, one_day tries again: five tries at most, and each wait is longer than the one before. After the last one, let the error out.
  When a row is refused, do not try again. Let the error out at once.
- Add a function: backfill(first, last, source, target). It runs one_day for each day, from first to last, both of them too.
  A day that fails does not stop the days after it. return a list of the days that failed.
  Your own data has one: a refund of 6 December has no amount, and nobody repaired it. The list has to say so.
- Commit everything in Git. Then ask the checker: python ../check_daily.py 2
"""

if (HERE / "shop-daily").exists():
    print("STOPPED: shop-daily is already here. Nothing was changed.")
    sys.exit(1)

project = {"databases.sql": DATABASES, "app.sql": APP, "house.sql": HOUSE, "data.sql": DATA, "engines.py": ENGINES, "load.py": LOAD, "count.py": COUNT, "total.py": TOTAL,
           "night.py": NIGHT, "backfill.py": BACKFILL, "compare.py": COMPARE, "look.py": LOOK, "repair.py": REPAIR, "trouble.py": TROUBLE, "refunds.py": REFUNDS, "TASK.md": TASK,
           "needs.txt": "sqlalchemy>=2.0.44,<3\npsycopg[binary]>=3.2.11,<4\n", ".gitignore": ".venv/\n__pycache__/\n"}

(HERE / "shop-daily").mkdir()
for name, text in project.items():
    (HERE / "shop-daily" / name).write_text(text, encoding="ascii", newline="\n")

print("Made  : shop-daily")
print("Data  : made up")
