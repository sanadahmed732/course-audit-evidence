# Makes the folder of lecture thirty-one: the database of an app, the ready parts of a pipeline, and the task.
# It reads one file of lecture thirty, 30/shop-profile/map.csv, and it never changes it.
# If that file is not there, or if it is not finished, this script writes the one of the lecture in its place, and it says so.
# It uses its own database, design. It never touches the databases of the earlier lectures. The connection is still the pg.env of lecture seventeen.
# Every file that you write in this lecture is made here, so your editor only has to open it and save it.
# All data is made up. There is no password in this file.
# Screen output is ASCII only.
import csv
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "30" / "shop-profile"

TABLES = r"""-- Makes the database of the app, and the empty tables of the pipeline. You can run this file as often as you like: psql -d design -f tables.sql
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP SCHEMA IF EXISTS shop, yesterday, later, work, report, control CASCADE;
CREATE SCHEMA shop;
CREATE SCHEMA yesterday;
CREATE SCHEMA later;
CREATE SCHEMA work;
CREATE SCHEMA report;
CREATE SCHEMA control;
-- The source. The app adds a line each time something happens to an order. written_at is when it wrote the line, in Cairo time. ordered_at is in UTC.
CREATE TABLE shop.branches (branch_id integer PRIMARY KEY, name text NOT NULL);
CREATE TABLE shop.orders (line_id integer PRIMARY KEY, order_id integer NOT NULL, branch_id integer, ordered_at timestamp NOT NULL, written_at timestamp NOT NULL,
    channel text NOT NULL, status text NOT NULL, items_amount numeric(10,2) NOT NULL);
CREATE TABLE shop.offers (offer_id integer PRIMARY KEY, name text NOT NULL, percent integer NOT NULL);
CREATE TABLE shop.reasons (reason_id integer PRIMARY KEY, reason text NOT NULL);
CREATE TABLE shop.drivers (driver_id integer PRIMARY KEY, area text NOT NULL, changed_at timestamp NOT NULL);
CREATE TABLE shop.stock (item_id integer PRIMARY KEY, pieces integer NOT NULL);
CREATE TABLE shop.visits (visit_id integer PRIMARY KEY, visited_at timestamp NOT NULL, page text NOT NULL);
CREATE TABLE shop.refunds (line_id integer PRIMARY KEY, refund_id integer NOT NULL, refunded_at timestamp NOT NULL, written_at timestamp NOT NULL, status text NOT NULL, amount numeric(10,2) NOT NULL);
-- The target, and what the pipeline remembers.
CREATE TABLE report.branches (LIKE shop.branches INCLUDING ALL);
CREATE TABLE report.offers (LIKE shop.offers INCLUDING ALL);
CREATE TABLE report.orders (order_id integer PRIMARY KEY, order_day date NOT NULL, branch text NOT NULL, status text NOT NULL, items_amount numeric(10,2) NOT NULL);
CREATE TABLE report.refunds (refund_id integer PRIMARY KEY, status text NOT NULL, amount numeric(10,2) NOT NULL);
CREATE TABLE control.watermarks (table_name text PRIMARY KEY, watermark timestamp NOT NULL);
CREATE TABLE control.checkpoints (job text PRIMARY KEY, done_until timestamp NOT NULL);
INSERT INTO control.watermarks VALUES ('orders', '-infinity'), ('refunds', '-infinity');
INSERT INTO shop.branches VALUES (1, 'Tanta'), (2, 'Alex'), (3, 'Cairo');
INSERT INTO shop.reasons VALUES (1, 'Damaged'), (2, 'Late'), (3, 'Wrong item'), (4, 'Other');
INSERT INTO shop.offers SELECT n, 'Offer ' || n, 5 + n * 7 % 6 * 5 FROM generate_series(1, 126) AS n WHERE n NOT IN (12, 40, 41, 77, 90, 118);
INSERT INTO shop.drivers SELECT n, (ARRAY['Center', 'East', 'West'])[1 + n % 3], timestamp '2026-02-01 09:00' + make_interval(days => n * 37 % 320, mins => n * 11) FROM generate_series(1, 62) AS n WHERE n NOT IN (17, 44);
INSERT INTO shop.stock SELECT n, n * 53 % 400 FROM generate_series(1, 900) AS n;
INSERT INTO shop.visits SELECT n, timestamp '2026-10-01 00:00' + n * interval '34 seconds', (ARRAY['/', '/offers', '/basket', '/orders'])[1 + n * 7 % 11 % 4] FROM generate_series(1, 200000) AS n;
-- What was there last night, to see what the app has deleted since then.
CREATE TABLE yesterday.offers AS SELECT n AS id FROM generate_series(1, 120) AS n;
CREATE TABLE yesterday.drivers AS SELECT n AS id FROM generate_series(1, 62) AS n;
CREATE TABLE yesterday.visits AS SELECT visit_id AS id FROM shop.visits WHERE visited_at <= '2026-12-17 21:00' ORDER BY visit_id DESC LIMIT 1;
CREATE TABLE yesterday.data_until (table_name text PRIMARY KEY, until timestamp NOT NULL);
INSERT INTO yesterday.data_until VALUES ('orders', '2026-12-17 22:00'), ('refunds', '2026-12-17 21:00'), ('visits', '2026-12-17 21:00'), ('drivers', '2026-12-17 21:00');
CREATE TEMP TABLE made AS
SELECT row_number() OVER (ORDER BY d, n)::integer AS id, timestamp '2026-01-01 10:00' + make_interval(days => d, mins => least(n * 960 / many + n * 7 % 9, 959)) AS cairo
FROM (SELECT d, 84 + d * 7 % 23 + CASE WHEN d % 7 IN (0, 1) THEN 25 ELSE 0 END AS many FROM generate_series(0, 352) AS d) AS days, LATERAL generate_series(0, many - 1) AS n;
CREATE TABLE later.orders AS
WITH orders AS (
    SELECT id, cairo, CASE WHEN id % 13000 = 777 THEN 'test' WHEN id * 7919::bigint % 100 < 60 THEN 'app' WHEN id * 7919::bigint % 100 < 86 THEN 'phone' ELSE 'web' END AS channel, id % 7 AS b,
        60 + id * 37::bigint % 97 * 3 + id % 4 * 0.25 AS items, id * 613::bigint % 100 AS h, id * 271::bigint % 100 < 20 AS twice
    FROM made
), steps AS (
    SELECT *, cairo + interval '1 minute' + step * make_interval(hours => 3 + (id % 60)) AS written
    FROM orders CROSS JOIN generate_series(0, 1) AS step
    WHERE step = 0 OR twice
)
SELECT row_number() OVER (ORDER BY written, id)::integer AS line_id, id AS order_id, CASE WHEN channel = 'web' THEN NULL WHEN b < 3 THEN 1 WHEN b < 5 THEN 2 ELSE 3 END AS branch_id,
    cairo AT TIME ZONE 'Africa/Cairo' AT TIME ZONE 'UTC' AS ordered_at, written AS written_at, channel,
    CASE WHEN step = 0 AND twice THEN 'on the way' WHEN h < 6 THEN 'cancelled' WHEN h < 9 THEN 'canceled' WHEN h < 11 THEN 'Cancelled' ELSE 'delivered' END AS status, items::numeric(10,2) AS items_amount
FROM steps
WHERE written <= '2026-12-19 22:00';
INSERT INTO shop.orders SELECT * FROM later.orders WHERE written_at <= '2026-12-18 22:00';
DELETE FROM later.orders WHERE written_at <= '2026-12-18 22:00';
INSERT INTO shop.refunds
SELECT row_number() OVER (ORDER BY written, n), n, asked, written, CASE WHEN step = 0 THEN 'asked' WHEN n % 6 = 0 THEN 'rejected' ELSE 'paid' END, 40 + n * 17 % 230
FROM (SELECT n, step, timestamp '2026-01-02 11:00' + n * interval '168 minutes' AS asked, timestamp '2026-01-02 11:02' + n * interval '168 minutes' + step * make_interval(hours => 5 + n % 70) AS written
    FROM generate_series(1, 3000) AS n, generate_series(0, 1) AS step) AS s
WHERE written <= '2026-12-18 21:00';
COMMIT;
\echo the app and the empty tables are ready
"""

NEXTDAY = r"""-- One day later: the app has written the lines of 19 December. psql -d design -f nextday.sql
\set QUIET on
BEGIN;
INSERT INTO shop.orders SELECT * FROM later.orders ON CONFLICT DO NOTHING;
COMMIT;
\echo 19 December is there now
"""

ONESHOT = """-- Everything in one query. How many orders did it bring?
SELECT count(*) AS orders
FROM (SELECT DISTINCT ON (order_id) * FROM shop.orders WHERE channel <> 'test' ORDER BY order_id, line_id DESC) AS o
JOIN shop.branches AS b ON b.branch_id = o.branch_id;
"""

STEPS = """-- The same work in three steps, with a count after each one.
WITH extracted AS (
    SELECT * FROM shop.orders
), transformed AS (
    SELECT DISTINCT ON (order_id) * FROM extracted WHERE channel <> 'test' ORDER BY order_id, line_id DESC
), loaded AS (
    SELECT t.order_id, b.name FROM transformed AS t JOIN shop.branches AS b ON b.branch_id = t.branch_id
)
SELECT '1 extract' AS step, count(*) AS lines, count(DISTINCT order_id) AS orders FROM extracted
UNION ALL
SELECT '2 transform', count(*), count(DISTINCT order_id) FROM transformed
UNION ALL
SELECT '3 load', count(*), count(DISTINCT order_id) FROM loaded
ORDER BY step;
"""

FACTS = """-- What we have to know about a table before we choose how to load it.
-- last_day: the lines written in the last day of the data. gone: what was there last night, and is not there now.
SELECT 'branches' AS source_table, (SELECT count(*) FROM shop.branches) AS lines, NULL::bigint AS last_day, 0 AS gone, '(none)' AS date_columns
UNION ALL
SELECT 'offers', (SELECT count(*) FROM shop.offers), NULL, (SELECT count(*) FROM yesterday.offers AS y WHERE NOT EXISTS (SELECT 1 FROM shop.offers AS o WHERE o.offer_id = y.id)), '(none)'
UNION ALL
SELECT 'orders', count(*), count(*) FILTER (WHERE written_at > '2026-12-17 22:00'), 0, 'ordered_at and written_at' FROM shop.orders;
"""

REFUNDFACTS = """-- The same facts for the 5 tables of the task.
SELECT 'reasons' AS source_table, (SELECT count(*) FROM shop.reasons) AS lines, NULL::bigint AS last_day, 0 AS gone, '(none)' AS date_columns
UNION ALL
SELECT 'drivers', count(*), count(*) FILTER (WHERE changed_at > '2026-12-17 21:00'), (SELECT count(*) FROM yesterday.drivers AS y WHERE NOT EXISTS (SELECT 1 FROM shop.drivers AS d WHERE d.driver_id = y.id)), 'changed_at' FROM shop.drivers
UNION ALL
SELECT 'stock', (SELECT count(*) FROM shop.stock), NULL, 0, '(none)'
UNION ALL
SELECT 'refunds', count(*), count(*) FILTER (WHERE written_at > '2026-12-17 21:00'), 0, 'refunded_at and written_at' FROM shop.refunds
UNION ALL
SELECT 'visits', count(*), count(*) FILTER (WHERE visited_at > '2026-12-17 21:00'), 0, 'visited_at' FROM shop.visits;
"""

COLUMNS = """-- One night, 18 December. Last night we stopped at 2026-12-17 22:00. What is new since then, by each of the two columns?
SELECT count(*) FILTER (WHERE written_at > '2026-12-17 22:00') AS by_written_at,
    count(*) FILTER (WHERE ordered_at AT TIME ZONE 'UTC' AT TIME ZONE 'Africa/Cairo' > '2026-12-17 22:00') AS by_ordered_at
FROM shop.orders;
"""

CLOCK = """-- The night of 17 December. The pipeline ran at 23:45, and the data that it saw stopped at 22:00.
-- What does the next night bring, if we write down 22:00, and if we write down 23:45?
SELECT count(*) FILTER (WHERE written_at > '2026-12-17 22:00') AS after_the_data,
    count(*) FILTER (WHERE written_at > '2026-12-17 23:45') AS after_the_clock,
    count(*) FILTER (WHERE written_at > '2026-12-17 22:00' AND written_at <= '2026-12-17 23:45') AS lost
FROM shop.orders;
"""

TRANSFORM = """-- The rules of map.csv, and nothing else. It reads work.new_orders, and it writes work.clean_orders.
DROP TABLE IF EXISTS work.clean_orders;
CREATE TABLE work.clean_orders AS
SELECT DISTINCT ON (o.order_id) o.order_id, (o.ordered_at AT TIME ZONE 'UTC' AT TIME ZONE 'Africa/Cairo')::date AS order_day, coalesce(b.name, 'Web') AS branch,
    CASE WHEN o.status IN ('canceled', 'Cancelled') THEN 'cancelled' ELSE o.status END AS status, o.items_amount
FROM work.new_orders AS o
LEFT JOIN :target.branches AS b ON b.branch_id = o.branch_id
WHERE o.channel <> 'test'
ORDER BY o.order_id, o.line_id DESC;
"""

EXTRACT = """-- Copies the lines of the source as they are, after one moment and until another one. It corrects nothing.
DROP TABLE IF EXISTS work.new_orders;
CREATE TABLE work.new_orders AS
SELECT * FROM :source.orders
"""

LOADNEW = """-- Writes work.clean_orders into the target, and moves the watermark. run.py runs it in the same transaction as the other steps.
"""

LOADFULL = """-- The full pattern: empties one table of the target, and copies all of the source. run.py runs it in one transaction.
TRUNCATE :target.:name;
INSERT INTO :target.:name SELECT * FROM :source.:name;
SELECT count(*) FROM :target.:name;
"""

SAME = """-- Is the target the same as if we had loaded everything again? We build it from all the lines, and we compare both ways.
WITH truth AS (
    SELECT DISTINCT ON (o.order_id) o.order_id, (o.ordered_at AT TIME ZONE 'UTC' AT TIME ZONE 'Africa/Cairo')::date AS order_day, coalesce(b.name, 'Web') AS branch,
        CASE WHEN o.status IN ('canceled', 'Cancelled') THEN 'cancelled' ELSE o.status END AS status, o.items_amount
    FROM shop.orders AS o
    LEFT JOIN shop.branches AS b ON b.branch_id = o.branch_id
    WHERE o.channel <> 'test'
    ORDER BY o.order_id, o.line_id DESC
)
SELECT (SELECT count(*) FROM truth) AS from_all_lines, (SELECT count(*) FROM report.orders) AS in_the_target,
    (SELECT count(*) FROM (SELECT * FROM truth EXCEPT SELECT * FROM report.orders) AS a) + (SELECT count(*) FROM (SELECT * FROM report.orders EXCEPT SELECT * FROM truth) AS b) AS different;
"""

PLAN = r"""# Reads config.json and a list of tables, and says what one night would move. It moves nothing: python plan.py loads.csv
import csv
import json
import subprocess
import sys

try:
    with open("config.json", encoding="utf-8") as file:
        config = json.load(file)
except json.JSONDecodeError as error:
    sys.exit(f"STOPPED  config.json, line {error.lineno}: a comma, a quote or a brace is missing")
with open(sys.argv[1], encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))
print(f"PLAN  from {config['source']} to {config['target']}, in the database {config['database']}")


def ask(question):
    done = subprocess.run(["psql", "-X", "-w", "-d", config["database"], "-At", "-c", question], capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr.strip().splitlines() or ["psql did not answer"])[0]))
        sys.exit(1)
    return done.stdout.strip()


everything = moved = 0
for row in rows:
    table = f"{config['source']}.{row['table']}"
    lines = int(ask(f"SELECT count(*) FROM {table}"))
    if row["pattern"] == "full":
        tonight, how = lines, "all of it"
    else:
        column = row["watermark"]
        last = f"SELECT max(id) FROM yesterday.{row['table']}" if column.endswith("_id") else f"SELECT until FROM yesterday.data_until WHERE table_name = '{row['table']}'"
        tonight, how = int(ask(f"SELECT count(*) FROM {table} WHERE {column} > ({last})")), f"new since last night, by {column}"
    print(f"{row['pattern']:<12} {row['table']:<9} {tonight:>7} of {lines:>7} lines, {how}")
    everything += lines
    moved += tonight
if rows:
    print(f"tonight      {moved} lines, and not {everything}")
"""

RUN = r"""# Runs the design. It decides nothing by itself: the settings are in config.json, and the pattern of each table is in loads.csv.
#   python run.py --first     brings all the old orders, a few days at a time, and writes a checkpoint after each step
#   python run.py             one night: each table by its pattern
#   --break-at 5 breaks step 5 on purpose, after its load and before it is finished
import argparse
import csv
import json
import subprocess
import sys
from datetime import datetime, timedelta

reader = argparse.ArgumentParser(prog="run.py", description="Run the pipeline of lecture thirty-one")
reader.add_argument("--first", action="store_true", help="the first load, step by step")
reader.add_argument("--break-at", type=int, default=0, metavar="STEP", help="break this step on purpose")
words = reader.parse_args()
try:
    with open("config.json", encoding="utf-8") as file:
        config = json.load(file)
except json.JSONDecodeError as error:
    sys.exit(f"STOPPED  config.json, line {error.lineno}: a comma, a quote or a brace is missing")
with open("loads.csv", encoding="utf-8", newline="") as file:
    loads = list(csv.DictReader(file))


def psql(*parts, **values):
    # Everything in one call is one transaction: all of it stays, or nothing of it.
    command = ["psql", "-X", "-w", "-q", "-At", "-1", "-v", "ON_ERROR_STOP=1", "-d", config["database"], "-v", f"source={config['source']}", "-v", f"target={config['target']}"]
    for name, value in values.items():
        command += ["-v", f"{name}={value}"]
    done = subprocess.run(command + list(parts), capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        lines = [line for line in done.stderr.splitlines() if "ERROR" in line or "error" in line] or ["psql did not answer"]
        print("STOPPED  " + ascii(lines[0].partition("ERROR:")[2].strip() or lines[0])[1:-1])
        sys.exit(1)
    return done.stdout.strip()


def full(name):
    print(f"full         {name:<9} {psql('-f', 'load_full.sql', name=name):>6} lines")


def new_orders(after, until, *more):
    count = psql("-f", "extract.sql", "-f", "transform.sql", "-f", "load_new.sql", "-c", "SELECT count(*) FROM work.new_orders", *more, after=after, until=until)
    return count.splitlines()[-1]


if words.first:
    full("branches")
    until = datetime.fromisoformat(psql("-c", f"SELECT max(written_at) FROM {config['source']}.orders"))
    start = datetime.fromisoformat(config["start_from"])
    done = psql("-c", "SELECT done_until FROM control.checkpoints WHERE job = 'first orders'")
    if done:
        print(f"CHECKPOINT   {done[:16]} is done, so we go on from there")
    step = 0
    while start < until:
        step += 1
        end = min(start + timedelta(days=config["days_a_step"]), until)
        if not done or end > datetime.fromisoformat(done):
            more = ["-c", "DO $$ BEGIN RAISE EXCEPTION 'broken on purpose'; END $$"] if step == words.break_at else []
            print(f"step {step:>2}      {start:%Y-%m-%d} to {end:%Y-%m-%d}", end=" ", flush=True)
            lines = new_orders(start, end, "-c", f"INSERT INTO control.checkpoints VALUES ('first orders', '{end}') ON CONFLICT (job) DO UPDATE SET done_until = EXCLUDED.done_until", "-c", "SELECT count(*) FROM work.new_orders", *more)
            print(f"{lines:>6} lines")
        start = end
    print("FINISHED")
    sys.exit()

for row in loads:
    if row["pattern"] == "full":
        full(row["table"])
    else:
        after = psql("-c", f"SELECT watermark FROM control.watermarks WHERE table_name = '{row['table']}'")
        if after == "-infinity":
            print(f"STOPPED  {row['table']} has no first load yet: python run.py --first")
            sys.exit(1)
        print(f"incremental  {row['table']:<9} {new_orders(after, 'infinity'):>6} lines after {after[:16]}")
print("FINISHED")
"""

TASK = """# Shop design: the task

The refunds need a pipeline too. You design it first, on paper, and you write its load only after that.

What we know
- shop.refunds gets a line each time something happens to a refund: asked, and later paid or rejected. The last line of a refund is the one that is true.
  written_at is when the app wrote the line. refunded_at is the day on which the customer asked, and it stays the same in all the lines of a refund.
- shop.visits gets a line for each page that somebody opens. A line never changes after that.
- shop.drivers has a changed_at, and the app deletes a driver who leaves.
- shop.stock changes all day, and it has no date.
- The copy of the refunds arrives at 23:00. The owner opens the report at 10:00 in the morning.
- What the tables look like tonight: psql -d design -f refundfacts.sql

All your files are here already. Open them, write in them and save them. You make no new file.

Part one: refundsteps.csv, refundloads.csv and refunddesign.md
- refundsteps.csv: 8 jobs. In step, write where each one belongs: extract, transform or load.
- refundloads.csv: table,pattern,watermark,why. One line for each table: reasons, drivers, stock, refunds and visits.
  pattern is full or incremental. watermark is a column of the table for incremental, and it stays empty for full.
  why is a short sentence with no comma. Try it with: python plan.py refundloads.csv
- refunddesign.md: one line for each name, as in design.md: a dash, the name, a colon and the value. Use these 5 names:
  - source: the schema that we read
  - target: the schema that we write
  - runs: every night, and the time, written like this: every night at 21:15
  - in_config: what we may want to change without touching the code
  - not_in_config: what never goes into that file, and where it stays
- Commit everything in Git. Then ask the checker: python ../check_design.py --part 1

Part two: refunddesign.md and refundload.sql
- refunddesign.md gets 6 more lines. Write them before the SQL:
  - watermark: which value we remember, and from which column
  - watermark_moves: when it moves
  - quiet_night: what happens to it in a night with no new lines
  - checkpoint: how the first load goes on after it breaks
  - after_a_failure: what is in the target after a night that broke
  - not_seen: what this pattern never sees
- refundload.sql: the incremental load of the refunds, in one file.
  It reads the watermark of refunds from control.watermarks. It takes from shop.refunds only the lines that were written after it.
  It writes them into report.refunds: one row for each refund, with the status and the amount of its last line.
  It moves the watermark. All of that is one transaction, from BEGIN to COMMIT.
  Try it twice: psql -d design -v ON_ERROR_STOP=1 -f refundload.sql
- The checker plays eight nights with your file, one after the other: also a quiet night, and a night that breaks.
- Commit everything in Git. Then ask the checker: python ../check_design.py --part 2
"""

STEPFILE = """job,step
ask the source which lines are new,
copy the new lines as they are,
keep only the last line of each refund,
take the minus away from an amount,
give one name to three spellings of paid,
write the rows into report.refunds,
move the watermark,
name a refund with no reason No reason,
"""

# The map of lecture thirty, as the lecture left it.
MAP = """target,source,rule,known,seen
week_start,shop.orders.ordered_at,the Saturday on or before the day in Cairo time,yes,the first hour is 8 and we open at 10: it is UTC
branch,shop.branches.name,left join on branch_id and no branch is Web,yes,261 lines have no branch and all are web
sales,shop.orders.items_amount,add up the last line of each order without cancelled in 3 spellings and without test,yes,183 repeated lines and 89 other spellings and 3 test lines
goal,,Who keeps the goal of each branch?,ask
"""


def pairs(text):
    """Of a map: each target with its source."""
    rows = list(csv.DictReader(io.StringIO(text)))
    return {row["target"]: row["source"] for row in rows}, "seen" in text.splitlines()[0]


def from_30(name, ours):
    """Your map of lecture thirty, if it is there and corrected. If not, ours."""
    try:
        yours = (OLD / name).read_text(encoding="ascii").rstrip() + "\n"
        if pairs(yours) == pairs(ours):
            return yours, "Yours : "
    except (OSError, UnicodeDecodeError, KeyError, IndexError):
        pass
    return ours, "Ours  : "


if (HERE / "shop-design").exists():
    print("STOPPED: shop-design is already here. Nothing was changed.")
    sys.exit(1)

rules, whose = from_30("map.csv", MAP)
project = {"tables.sql": TABLES, "nextday.sql": NEXTDAY, "oneshot.sql": ONESHOT, "steps.sql": STEPS, "facts.sql": FACTS, "refundfacts.sql": REFUNDFACTS, "columns.sql": COLUMNS, "clock.sql": CLOCK,
           "extract.sql": EXTRACT, "transform.sql": TRANSFORM, "load_new.sql": LOADNEW, "load_full.sql": LOADFULL, "same.sql": SAME, "plan.py": PLAN, "run.py": RUN, "map.csv": rules,
           "config.json": "{\n", "loads.csv": "table,pattern,watermark,why\n", "design.md": "# Design: the orders, from the app to the report\n",
           "refundsteps.csv": STEPFILE, "refundloads.csv": "table,pattern,watermark,why\n", "refunddesign.md": "# Design: the refunds, from the app to the report\n",
           "refundload.sql": "-- One night of the refunds: psql -d design -v ON_ERROR_STOP=1 -f refundload.sql\n", "TASK.md": TASK}

(HERE / "shop-design").mkdir()
for name, text in project.items():
    (HERE / "shop-design" / name).write_text(text, encoding="ascii", newline="\n")

print("Made  : shop-design")
print(whose + "map.csv")
print("Data  : made up")
