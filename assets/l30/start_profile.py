# Makes the folder of lecture thirty: the copy that the app of the shop sends, the ready files, and the task.
# It reads four files of lecture twenty-nine, in 29/shop-spec: spec.md, map.csv, refunds.md and refundmap.csv. It never changes them.
# If one is not there, or if it is not finished, it writes the one of the lecture in its place, and it says so.
# It uses its own database, profile. It never touches the databases of the earlier lectures. The connection is still the pg.env of lecture seventeen.
# Every file that you write in this lecture is made here, so your editor only has to open it and save it.
# All data is made up. There is no password in this file.
# Screen output is ASCII only.
import csv
import io
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "29" / "shop-spec"

TABLES = r"""-- Makes the copy that the app of the shop sends. You can run this file as often as you like: psql -d profile -f tables.sql
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP SCHEMA IF EXISTS shop, finance CASCADE;
CREATE SCHEMA shop;
CREATE SCHEMA finance;
CREATE TABLE shop.branches (branch_id integer PRIMARY KEY, name text NOT NULL);
CREATE TABLE shop.orders (line_id integer PRIMARY KEY, order_id integer, branch_id integer, ordered_at timestamp, channel text, status text,
    amount numeric(10,2), items_amount numeric(10,2), delivery_fee numeric(10,2));
CREATE TABLE shop.reasons (reason_id integer PRIMARY KEY, reason text NOT NULL);
CREATE TABLE shop.refunds (line_id integer PRIMARY KEY, refund_id integer, order_id integer, refunded_at timestamp, paid_at timestamp, status text, reason_id integer, amount numeric(10,2));
-- We write this one ourselves, in Cairo time: which night came, at what time, and until when its data goes.
CREATE TABLE shop.arrivals (feed text, night date, arrived_at timestamp NOT NULL, data_until timestamp NOT NULL, PRIMARY KEY (feed, night));
CREATE TABLE finance.closed_weeks (week_start date, branch text, sales numeric(10,2) NOT NULL, PRIMARY KEY (week_start, branch));
-- All that the app team wrote about its columns.
COMMENT ON COLUMN shop.orders.order_id IS 'number of the order';
COMMENT ON COLUMN shop.orders.branch_id IS 'the branch';
COMMENT ON COLUMN shop.orders.ordered_at IS 'time of the order';
COMMENT ON COLUMN shop.orders.status IS 'where the order is';
COMMENT ON COLUMN shop.orders.amount IS 'the amount';
COMMENT ON COLUMN shop.orders.delivery_fee IS 'the delivery fee';
COMMENT ON COLUMN shop.refunds.refund_id IS 'number of the refund';
COMMENT ON COLUMN shop.refunds.order_id IS 'number of the order';
COMMENT ON COLUMN shop.refunds.refunded_at IS 'time of the refund';
COMMENT ON COLUMN shop.refunds.status IS 'where the refund is';
COMMENT ON COLUMN shop.refunds.amount IS 'the amount';
INSERT INTO shop.branches VALUES (1, 'Tanta'), (2, 'Alex'), (3, 'Cairo');
INSERT INTO shop.reasons VALUES (1, 'Damaged'), (2, 'Late'), (3, 'Wrong item');
CREATE TEMP TABLE made AS
WITH days AS (SELECT d, 30 + d * 5 % 9 + CASE WHEN d % 7 IN (4, 5) THEN 12 ELSE 0 END AS many FROM generate_series(0, 47) AS d),
moments AS (SELECT timestamp '2026-11-01 10:00' + make_interval(days => d, mins => least(n * 960 / many + (d * 13 + n * 7) % 15, 959)) AS cairo FROM days, generate_series(0, many - 1) AS n),
orders AS (SELECT 1000 + row_number() OVER (ORDER BY cairo)::integer AS id, cairo FROM moments WHERE cairo < '2026-12-18 22:00')
SELECT id, cairo, CASE WHEN id * 7919 % 100 < 60 THEN 'app' WHEN id * 7919 % 100 < 86 THEN 'phone' ELSE 'web' END AS channel, id * 31 % 7 AS b,
    60 + id * 37 % 97 * 3 + id * 11 % 4 * 0.25 + CASE WHEN id % 19 = 0 THEN 160 ELSE 0 END AS items,
    CASE WHEN id * 613 % 100 < 6 THEN 'cancelled' WHEN id * 613 % 100 < 9 THEN 'canceled' WHEN id * 613 % 100 < 11 THEN 'Cancelled' WHEN cairo > '2026-12-18 12:00' THEN 'on the way' ELSE 'delivered' END AS status
FROM orders;
UPDATE made SET items = 8400 WHERE id = (SELECT min(id) FROM made WHERE cairo >= '2026-12-09 15:00' AND channel = 'phone' AND b IN (3, 4) AND status = 'delivered');
INSERT INTO made SELECT 9000 + n, at, 'test', 0, 99999, 'delivered' FROM (VALUES (1, timestamp '2026-11-10 13:05'), (2, '2026-12-07 13:10'), (3, '2026-12-15 13:20')) AS t (n, at);
INSERT INTO shop.orders
SELECT row_number() OVER (ORDER BY cairo + step * interval '3 hours', id, step), id, CASE WHEN channel = 'web' THEN NULL WHEN b < 3 THEN 1 WHEN b < 5 THEN 2 ELSE 3 END, cairo - interval '2 hours', channel,
    CASE WHEN step = 0 AND twice THEN 'on the way' ELSE status END, items + fee, items, fee
FROM (SELECT *, CASE WHEN channel = 'web' THEN 30 WHEN b < 3 THEN 20 ELSE 25 END AS fee, channel <> 'test' AND (status ILIKE 'cance%' AND id % 3 > 0 OR status = 'delivered' AND id * 271 % 100 < 7) AS twice FROM made) AS m
CROSS JOIN generate_series(0, 1) AS step
WHERE step = 0 OR twice;
CREATE TEMP TABLE back AS
SELECT row_number() OVER (ORDER BY o.ordered_at)::integer AS id, o.order_id, o.ordered_at + interval '27 hours' AS asked, o.items_amount AS items
FROM shop.orders AS o
WHERE o.order_id % 11 = 0 AND o.branch_id IS NOT NULL AND o.status = 'delivered' AND o.channel <> 'test' AND o.ordered_at < '2026-12-12' AND (SELECT count(*) FROM shop.orders AS p WHERE p.order_id = o.order_id) = 1;
INSERT INTO shop.refunds
SELECT row_number() OVER (ORDER BY asked + again * interval '1 day', id, again), 500 + id, order_id, asked, CASE WHEN id % 6 > 0 THEN asked + make_interval(days => 1 + id % 4) END, CASE WHEN id % 6 > 0 THEN 'paid' ELSE 'rejected' END,
    CASE WHEN id % 13 = 5 THEN NULL WHEN id % 29 = 7 THEN 9 ELSE 1 + id % 3 END, round(items / (1 + id % 2), 2) * CASE WHEN id % 6 > 0 AND id % 8 = 3 THEN -1 ELSE 1 END
FROM back CROSS JOIN generate_series(0, 1) AS again
WHERE again = 0 OR id % 12 = 4;
INSERT INTO shop.arrivals SELECT 'orders', night, night + time '23:30', night + time '22:00' FROM generate_series(date '2026-11-01', '2026-12-18', '1 day') AS night WHERE night NOT IN ('2026-11-17', '2026-12-08');
INSERT INTO shop.arrivals SELECT 'refunds', night, night + time '23:00', night + time '21:00' FROM generate_series(date '2026-11-01', '2026-12-18', '1 day') AS night WHERE night NOT IN ('2026-11-09', '2026-11-24', '2026-12-13');
-- What the accountant closed, in whole pounds. Web is his name for the orders that no branch sent.
INSERT INTO finance.closed_weeks VALUES ('2026-12-05', 'Tanta', 20140), ('2026-12-05', 'Alex', 20815), ('2026-12-05', 'Cairo', 10598), ('2026-12-05', 'Web', 5625);
COMMIT;
\echo the copy of the app is ready
"""

FIELDS = """-- The columns of one table, and what the app team wrote about each one: psql -d profile -v table=orders -f fields.sql
SELECT column_name, data_type, coalesce(col_description(('shop.' || :'table')::regclass, ordinal_position), '(nobody said)') AS the_app_team_says
FROM information_schema.columns
WHERE table_schema = 'shop' AND table_name = :'table'
ORDER BY ordinal_position;
"""

MEANING = """-- What is inside amount? We try two answers on every line.
SELECT count(*) AS lines,
    count(*) FILTER (WHERE amount = items_amount) AS items_only,
    count(*) FILTER (WHERE amount = items_amount + delivery_fee) AS items_and_fee
FROM shop.orders;
"""

NIGHTS = """-- The app promised a file every night. Which nights did not come? psql -d profile -v feed=orders -f nights.sql
SELECT count(*) AS nights, count(a.night) AS arrived, string_agg(n.night::date::text, ' and ') FILTER (WHERE a.night IS NULL) AS did_not_come
FROM generate_series(date '2026-11-01', '2026-12-18', '1 day') AS n (night)
LEFT JOIN shop.arrivals AS a ON a.night = n.night AND a.feed = :'feed';
"""

FRESH = """-- How old is the data when the owner opens the report? psql -d profile -v now='2026-12-19 09:00' -f fresh.sql
SELECT max(data_until) AS data_until, timestamp :'now' AS opened_at, round(extract(epoch FROM timestamp :'now' - max(data_until)) / 3600, 1) AS age_hours
FROM shop.arrivals
WHERE feed = 'orders' AND arrived_at <= timestamp :'now';
"""

HOURS = """-- The lines by the hour in ordered_at. The shop opens at 10 in the morning, and it closes at 2 at night.
SELECT extract(hour FROM ordered_at)::integer AS hour, count(*) AS lines, repeat('#', (count(*) / 10)::integer) AS bar
FROM shop.orders
GROUP BY 1
ORDER BY 1;
"""

AMOUNTS = """-- What is a usual order, and what is far away from it?
SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY items_amount) AS median, round(avg(items_amount), 2) AS average,
    percentile_cont(0.99) WITHIN GROUP (ORDER BY items_amount) AS percentile_99, max(items_amount) AS largest
FROM shop.orders;
SELECT order_id, channel, status, items_amount
FROM shop.orders
ORDER BY items_amount DESC, order_id
LIMIT 5;
"""

BEFORE = """-- One week, built from the map as lecture twenty-nine wrote it, beside the numbers of the accountant.
WITH ours AS (
    SELECT b.name AS branch, sum(o.amount) AS sales
    FROM shop.orders AS o
    JOIN shop.branches AS b ON b.branch_id = o.branch_id
    WHERE o.status <> 'cancelled' AND o.ordered_at >= '2026-12-05' AND o.ordered_at < '2026-12-12'
    GROUP BY b.name
)
SELECT c.branch, o.sales AS by_the_map, c.sales AS accountant, round(abs(o.sales - c.sales) * 100 / c.sales, 2) AS percent
FROM finance.closed_weeks AS c
LEFT JOIN ours AS o ON o.branch = c.branch
ORDER BY c.branch;
"""

AFTER = """-- The same week, built from the same map after the corrections, beside the numbers of the accountant.
WITH last_lines AS (
    SELECT DISTINCT ON (order_id) *, ordered_at AT TIME ZONE 'UTC' AT TIME ZONE 'Africa/Cairo' AS cairo_time
    FROM shop.orders
    ORDER BY order_id, line_id DESC
), ours AS (
    SELECT coalesce(b.name, 'Web') AS branch, sum(o.items_amount) AS sales
    FROM last_lines AS o
    LEFT JOIN shop.branches AS b ON b.branch_id = o.branch_id
    WHERE o.status NOT IN ('cancelled', 'canceled', 'Cancelled') AND o.channel <> 'test' AND o.cairo_time >= '2026-12-05' AND o.cairo_time < '2026-12-12'
    GROUP BY 1
)
SELECT c.branch, o.sales AS by_the_map, c.sales AS accountant, round(abs(o.sales - c.sales) * 100 / c.sales, 2) AS percent
FROM finance.closed_weeks AS c
LEFT JOIN ours AS o ON o.branch = c.branch
ORDER BY c.branch;
"""

SOURCES = r"""# Reads a map, and asks the database whether each source is really there: python sources.py map.csv
import csv
import subprocess
import sys

question = "SELECT table_schema || '.' || table_name || '.' || column_name FROM information_schema.columns"
done = subprocess.run(["psql", "-X", "-w", "-d", "profile", "-At", "-c", question], capture_output=True, encoding="utf-8", errors="replace")
if done.returncode:
    print("STOPPED: " + ascii((done.stderr.strip().splitlines() or ["psql did not answer"])[0]))
    sys.exit(1)
there = set(done.stdout.split())
with open(sys.argv[1], encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))
missing = 0
for row in rows:
    if row["known"] == "ask":
        print(f"ASK     {row['target']}: {row['rule']}")
    elif row["source"] in there:
        print(f"OK      {row['target']} comes from {row['source']}")
    else:
        print(f"MISSING {row['target']}: there is no {row['source']}")
        missing += 1
print(f"{len(rows)} targets")
sys.exit(1 if missing else 0)
"""

TASK = """# Shop profile: the task

In lecture twenty-nine you wrote refundmap.csv from the names of the columns. Now the app sends its real refunds, in shop.refunds.
Nobody explained them to you. You profile them, and then you correct the same map. You do not write a new one.

What we know
- The owner opens the report on day 1, at 10:00. In refunds.md he asked for data that is at most 10 hours old.
- shop.arrivals is ours, in Cairo time: the night that came, arrived_at, and data_until. feed is orders or refunds.
- The times in shop.refunds are in Cairo time already.
- All that the app team wrote about its columns: psql -d profile -v table=refunds -f fields.sql

All your files are here already. Open them, write in them and save them. You make no new file.
Lines means the lines of shop.refunds. All of them count, also the lines that came twice.

Part one: refundsize.sql and refundprofile.md
- refundsize.sql: one SELECT that gives one row, with the columns lines, refunds, data_until and age_hours.
  lines counts the lines, and refunds counts each refund_id once.
  data_until is the latest one of the refunds that had arrived when he opens the report. age_hours is how old that is, with one decimal.
  The time comes from outside, as in fresh.sql. Try it with: psql -d profile -v now='2026-12-01 10:00' -f refundsize.sql
- refundprofile.md: one line for each name, as in profile.md: a dash, the name, a colon and the value. Use these 8 names:
  - one_line: what one line is
  - lines: a number
  - refunds: a number
  - arrives: how often it comes
  - missing_nights: a number. Try nights.sql with -v feed=refunds
  - asked_age_hours: a number, from refunds.md
  - age_hours: a number, what the source really has on 2026-12-01 at 10:00
  - fresh_enough: yes or no
- Commit everything in Git. Then ask the checker: python ../check_profile.py --part 1

Part two: refundvalues.sql, refundprofile.md and refundmap.csv
- refundvalues.sql: one SELECT that gives 4 rows, with the columns problem and lines. The names in problem are:
  no reason: lines whose reason_id is empty, or is not in shop.reasons
  repeated refunds: how many lines there are more than there are refunds
  below zero: lines whose amount is below zero
  no paid day: lines whose paid_at is empty
- refundprofile.md gets 5 more lines: no_reason, repeated_refunds, below_zero, no_paid_day, and to_ask.
  The first four are the numbers of refundvalues.sql. to_ask is one question for the owner or for the app team, with a question mark.
- refundmap.csv: correct the map of lecture twenty-nine. The same 5 targets stay: month, branch, reason, refunds and whose_fault.
  Add a column named seen at the end of the first line, and in each line that has a source, write the number that you saw.
  - month: two columns look like the day of the refund. Count them both by status. Which one is the day on which the money went back? seen: the lines with no paid day.
  - branch: seen: the lines whose order has no branch.
  - reason: the rule says what happens to a refund with no reason. seen: how many there are.
  - refunds: the rule says that each refund counts once, and what happens to an amount below zero. An amount below zero is money that went back too, the app only writes
    it with a minus. seen: both numbers.
  - whose_fault: a profile cannot answer it. It stays a question, as it is.
  No commas inside a column. Try it with: python sources.py refundmap.csv
- Commit everything in Git. Then ask the checker: python ../check_profile.py --part 2

After the lecture, for yourself: take one file from your own work, or from a public source, and write the same page about it.
Leave the names and the phone numbers of people out of it.
"""

# The four files of lecture twenty-nine, as the lecture left them.
SPEC = """# Weekly sales by branch

- question: How much did each branch sell each week?
- decision: Every Saturday the owner sends more stock to the branch that sold the most.
- reader: the owner
- metric: sales, the amount of the orders that are not cancelled
- excludes: cancelled orders, refunds and delivery fees
- unit: EGP
- grain: one branch in one week
- key: week_start branch
- week: starts on Saturday
- ready_by: Saturday 09:00
- max_age_hours: 9
- allowed_error_percent: 0.5
- against: finance.closed_weeks
- missing_rows: 0
- repeated_keys: 0
- out_of_scope: the goal of each branch
- signed_by: the owner on 2026-12-17
"""
MAP = """target,source,rule,known
week_start,shop.orders.ordered_at,the Saturday on or before the day,yes
branch,shop.branches.name,join on branch_id,yes
sales,shop.orders.amount,add up the orders that are not cancelled,yes
goal,,Who keeps the goal of each branch?,ask
"""
REFUNDS = """# Monthly refunds by branch and reason

- question: How much money went back to customers each month, by branch and by reason?
- decision: On the first day of the month the owner calls the branch with the most refunds and asks about its biggest reason.
- reader: the owner
- metric: refunds, the amount of the refunds that were paid
- excludes: rejected refunds and delivery fees
- unit: EGP
- grain: one reason in one branch in one month
- key: month branch reason
- month_of: refund
- ready_by: day 1 10:00
- max_age_hours: 10
- allowed_error_percent: 0.5
- against: finance.closed_months
- missing_rows: 0
- repeated_keys: 0
- out_of_scope: whose fault each reason is
- signed_by: the owner on 2026-12-20
"""
REFUNDMAP = """target,source,rule,known
month,shop.refunds.refunded_at,the month in which the money went back,yes
branch,shop.branches.name,the branch of the order,yes
reason,shop.reasons.reason,join on reason_id,yes
refunds,shop.refunds.amount,add up the refunds that were paid,yes
whose_fault,,Who decides whose fault each reason is?,ask
"""


def pairs(text):
    """Of a map: each target with its source. Of a page: how old the data may be."""
    if text.startswith("target,"):
        return {row["target"]: row["source"] for row in csv.DictReader(io.StringIO(text))}
    return re.findall(r"^[-*] max_age_hours: *([0-9.]+) *$", text, re.MULTILINE)


def from_29(name, ours):
    """Your file of lecture twenty-nine, if it is there and finished. If not, ours."""
    try:
        yours = (OLD / name).read_text(encoding="ascii").rstrip() + "\n"
        if pairs(yours) == pairs(ours):
            kept.append(name)
            return yours
    except (OSError, UnicodeDecodeError, KeyError):
        pass
    written.append(name)
    return ours


if (HERE / "shop-profile").exists():
    print("STOPPED: shop-profile is already here. Nothing was changed.")
    sys.exit(1)

kept, written = [], []
project = {"tables.sql": TABLES, "fields.sql": FIELDS, "meaning.sql": MEANING, "nights.sql": NIGHTS, "fresh.sql": FRESH, "hours.sql": HOURS, "amounts.sql": AMOUNTS,
           "before.sql": BEFORE, "after.sql": AFTER, "sources.py": SOURCES,
           "spec.md": from_29("spec.md", SPEC), "map.csv": from_29("map.csv", MAP), "refunds.md": from_29("refunds.md", REFUNDS), "refundmap.csv": from_29("refundmap.csv", REFUNDMAP),
           "profile.md": "# Source profile: the orders of the app\n",
           "size.sql": "-- How much is there, and from when until when? psql -d profile -f size.sql\n",
           "values.sql": "-- What is wrong with the values, and how often? psql -d profile -f values.sql\n",
           "refundprofile.md": "# Source profile: the refunds of the app\n",
           "refundsize.sql": "-- How much is there, and how old is it? psql -d profile -v now='2026-12-01 10:00' -f refundsize.sql\n",
           "refundvalues.sql": "-- What is wrong with the values, and how often? psql -d profile -f refundvalues.sql\n", "TASK.md": TASK}

(HERE / "shop-profile").mkdir()
for name, text in project.items():
    (HERE / "shop-profile" / name).write_text(text, encoding="ascii", newline="\n")

print("Made  : shop-profile")
if kept:
    print("Yours : " + ", ".join(kept))
if written:
    print("Ours  : " + ", ".join(written))
print("Data  : made up")
