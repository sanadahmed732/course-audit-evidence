# Makes the folder of lecture twenty-nine: a shop with three branches, the ready files, and the task.
# It uses its own database, delivery. It never touches the databases of the earlier lectures. The connection is still the pg.env of lecture seventeen.
# Every file that you write in this lecture is made here, with its first line in it, so your editor only has to open it and save it.
# All data is made up. There is no password in this file.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

TABLES = r"""-- Makes the shop, and the numbers of the accountant. You can run this file as often as you like: psql -d delivery -f tables.sql
-- It empties report too, so run build.sql and refundbuild.sql again after it.
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP SCHEMA IF EXISTS shop, finance, report CASCADE;
CREATE SCHEMA shop;
CREATE SCHEMA finance;
CREATE SCHEMA report;
CREATE TABLE shop.branches (branch_id integer PRIMARY KEY, name text NOT NULL);
CREATE TABLE shop.orders (order_id integer PRIMARY KEY, branch_id integer NOT NULL REFERENCES shop.branches, ordered_at timestamp NOT NULL,
    status text NOT NULL, amount numeric(10,2) NOT NULL, delivery_fee numeric(10,2) NOT NULL);
CREATE TABLE shop.reasons (reason_id integer PRIMARY KEY, reason text NOT NULL);
CREATE TABLE shop.refunds (refund_id integer PRIMARY KEY, order_id integer NOT NULL REFERENCES shop.orders, refunded_at timestamp NOT NULL,
    reason_id integer NOT NULL REFERENCES shop.reasons, status text NOT NULL, amount numeric(10,2) NOT NULL);
-- Until when the copy of the shop reaches, for each report.
CREATE TABLE shop.loads (report text PRIMARY KEY, loaded_until timestamp NOT NULL);
-- What the accountant closed, in whole pounds.
CREATE TABLE finance.closed_weeks (week_start date, branch text, sales numeric(10,2) NOT NULL, PRIMARY KEY (week_start, branch));
CREATE TABLE finance.closed_months (month text, branch text, reason text, refunds numeric(10,2) NOT NULL, PRIMARY KEY (month, branch, reason));
INSERT INTO shop.branches VALUES (1, 'Tanta'), (2, 'Alex'), (3, 'Cairo');
INSERT INTO shop.orders VALUES
    (1, 1, '2026-12-05 10:00', 'delivered', 200.00, 20.00), (2, 2, '2026-12-06 12:10', 'delivered', 300.00, 25.00), (3, 1, '2026-12-07 13:00', 'delivered', 250.00, 20.00),
    (4, 3, '2026-12-08 17:30', 'delivered', 400.00, 30.00), (5, 2, '2026-12-09 11:15', 'cancelled', 150.00, 25.00), (6, 2, '2026-12-10 19:40', 'delivered', 200.00, 25.00),
    (7, 1, '2026-12-11 23:50', 'delivered', 150.00, 20.00), (8, 3, '2026-12-12 09:20', 'delivered', 100.00, 30.00), (9, 1, '2026-12-12 18:05', 'delivered', 500.00, 20.00),
    (10, 2, '2026-12-13 14:00', 'delivered', 350.00, 25.00), (11, 3, '2026-12-14 16:45', 'cancelled', 300.00, 30.00), (12, 3, '2026-12-15 10:30', 'delivered', 320.00, 30.00),
    (13, 1, '2026-12-16 20:00', 'on the way', 180.00, 20.00), (14, 2, '2026-12-17 12:00', 'delivered', 220.00, 25.00), (15, 1, '2026-12-18 23:55', 'delivered', 120.00, 20.00),
    (901, 1, '2026-10-28 11:00', 'delivered', 180.40, 20.00), (902, 2, '2026-11-05 12:00', 'delivered', 260.00, 25.00), (903, 1, '2026-11-10 13:00', 'delivered', 140.00, 20.00),
    (904, 3, '2026-11-15 14:00', 'delivered', 190.00, 30.00), (905, 2, '2026-11-18 15:00', 'delivered', 170.00, 25.00), (906, 2, '2026-11-25 16:00', 'delivered', 150.00, 25.00),
    (907, 3, '2026-10-03 17:00', 'delivered', 155.00, 30.00);
INSERT INTO shop.reasons VALUES (1, 'Damaged'), (2, 'Late'), (3, 'Wrong item');
INSERT INTO shop.refunds VALUES
    (1, 3, '2026-12-13 10:00', 1, 'paid', 120.00), (2, 10, '2026-12-14 10:00', 2, 'rejected', 350.00), (3, 901, '2026-11-03 10:00', 1, 'paid', 80.40),
    (4, 902, '2026-11-08 10:00', 2, 'paid', 60.00), (5, 903, '2026-11-12 10:00', 1, 'paid', 40.00), (6, 904, '2026-11-20 10:00', 3, 'paid', 90.00),
    (7, 905, '2026-11-21 10:00', 2, 'rejected', 70.00), (8, 906, '2026-12-02 10:00', 2, 'paid', 50.00), (9, 907, '2026-10-10 10:00', 2, 'paid', 55.00);
INSERT INTO shop.loads VALUES ('weekly_sales', '2026-12-19 00:00'), ('monthly_refunds', '2026-12-01 00:00');
INSERT INTO finance.closed_weeks VALUES ('2026-12-05', 'Tanta', 600), ('2026-12-05', 'Alex', 501), ('2026-12-05', 'Cairo', 400),
    ('2026-12-12', 'Tanta', 801), ('2026-12-12', 'Alex', 570), ('2026-12-12', 'Cairo', 420);
INSERT INTO finance.closed_months VALUES ('2026-10', 'Cairo', 'Late', 55), ('2026-11', 'Alex', 'Late', 60), ('2026-11', 'Cairo', 'Wrong item', 90), ('2026-11', 'Tanta', 'Damaged', 120);
COMMIT;
\echo the shop is ready
"""

SALES = """-- How much did we sell in the week from Saturday 12 December? Three answers, and each one is added up right.
WITH week AS (SELECT * FROM shop.orders WHERE ordered_at >= '2026-12-12' AND ordered_at < '2026-12-19')
SELECT 'every order' AS meaning, sum(amount) AS sales FROM week
UNION ALL
SELECT 'without the cancelled orders', sum(amount) FROM week WHERE status <> 'cancelled'
UNION ALL
SELECT 'and minus the refunds', sum(amount) - (SELECT sum(amount) FROM shop.refunds WHERE status = 'paid' AND refunded_at >= '2026-12-12' AND refunded_at < '2026-12-19')
FROM week WHERE status <> 'cancelled';
"""

WEEK = """-- The last week, twice: from Saturday 12 December, and from Monday 14 December. date_trunc('week', ...) always starts on Monday.
SELECT b.name AS branch,
    sum(o.amount) FILTER (WHERE o.ordered_at >= '2026-12-12') AS from_saturday,
    sum(o.amount) FILTER (WHERE date_trunc('week', o.ordered_at) = '2026-12-14') AS from_monday
FROM shop.orders AS o
JOIN shop.branches AS b ON b.branch_id = o.branch_id
WHERE o.status <> 'cancelled'
GROUP BY b.name
ORDER BY from_saturday DESC;
"""

FRESH = """-- How old is the data when somebody opens the report? psql -d delivery -v now='2026-12-19 09:00' -f fresh.sql
SELECT loaded_until, timestamp :'now' AS opened_at, round(extract(epoch FROM timestamp :'now' - loaded_until) / 3600, 1) AS age_in_hours
FROM shop.loads
WHERE report = 'weekly_sales';
"""

BUILD = r"""-- Builds report.weekly_sales: psql -d delivery -f build.sql
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
DROP TABLE IF EXISTS report.weekly_sales;
CREATE TABLE report.weekly_sales AS
SELECT o.ordered_at::date - (extract(dow FROM o.ordered_at)::integer + 1) % 7 AS week_start, b.name AS branch, sum(o.amount) AS sales
FROM shop.orders AS o
JOIN shop.branches AS b ON b.branch_id = o.branch_id
WHERE o.ordered_at >= '2026-12-05'
GROUP BY week_start, b.name;
\echo weekly_sales is built
"""

REFUNDBUILD = r"""-- Builds report.monthly_refunds, for your own tests: psql -d delivery -f refundbuild.sql
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
DROP TABLE IF EXISTS report.monthly_refunds;
CREATE TABLE report.monthly_refunds AS
SELECT to_char(r.refunded_at, 'YYYY-MM') AS month, b.name AS branch, s.reason, sum(r.amount) AS refunds
FROM shop.refunds AS r
JOIN shop.reasons AS s ON s.reason_id = r.reason_id
JOIN shop.orders AS o ON o.order_id = r.order_id
JOIN shop.branches AS b ON b.branch_id = o.branch_id
WHERE r.status = 'paid' AND r.refunded_at < '2026-12-01'
GROUP BY 1, 2, 3;
\echo monthly_refunds is built
"""

SOURCES = r'''# Reads a map, and asks the database whether each source is really there: python sources.py map.csv
import csv
import subprocess
import sys

question = "SELECT table_schema || '.' || table_name || '.' || column_name FROM information_schema.columns"
done = subprocess.run(["psql", "-X", "-w", "-d", "delivery", "-At", "-c", question], capture_output=True, encoding="utf-8", errors="replace")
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
sys.exit(1 if missing else 0)
'''

TASK = """# Shop spec: the task

The owner asks one more thing: "What about the refunds?" We asked him back. This is what he said.
- What do you do with the number?
  "On the first day of each month I call the branch with the most refunds, and I ask about its biggest reason."
- What is a refund?
  "Money that went back to a customer. A refund that we rejected is not one. The delivery fee is not in it, we keep that."
- Which month?
  "The month in which the money went back. I do not care when the order was."
- When do you open it?
  "On day 1, at 10 in the morning. I would love to see it in real time. But I only look once a month."
- How old may it be?
  "It must have all of the last month, until midnight." At 10 in the morning, midnight is 10 hours ago.
- How exact?
  "The accountant closes each month. Half a percent more or less is nothing to me. But no reason and no branch may be missing, and none may be there twice."
  His numbers are in finance.closed_months.
- What else would you like to see?
  "Whose fault each reason is, ours or the customer's." Nobody has written that down anywhere.

All your files are here already. Open them, write in them and save them. You make no new file.

Part one: refunds.md
Write one line for each name, as in spec.md: a dash, the name, a colon and the value. Use these 11 names:
- question: one sentence that ends with a question mark
- decision: what the owner does when he sees the number
- reader: who opens it
- metric: what is added up
- excludes: what is not in it
- unit: the money
- grain: what one row is
- key: the columns that make a row the only one, with a space between them. The columns of the report are month, branch, reason and refunds.
- month_of: the word order or the word refund
- ready_by: the moment when he opens it, the day of the month and the time, written like this: day 15 16:30
- max_age_hours: a number, how old the data may be at that moment
No words that nobody can measure, such as real time, soon, accurate or everything. The page stays under 40 lines.
Commit it in Git. Then ask the checker: python ../check_spec.py --part 1

Part two: refunds.md, refundmap.csv and refundtest.sql
- refunds.md gets 6 more lines:
  - allowed_error_percent: a number
  - against: the table that we compare with
  - missing_rows: a number
  - repeated_keys: a number
  - out_of_scope: what is not in this version
  - signed_by: who said yes, and on which day, written like this: 2026-12-20
- refundmap.csv: target,source,rule,known. One line for each target: month, branch, reason, refunds and whose_fault.
  source is schema.table.column. rule says what we do with it. known is yes.
  If nobody knows where it comes from, leave source empty, write ask in known, and write the question in rule, with a question mark.
  No commas inside a column. Try it with: python sources.py refundmap.csv
- refundtest.sql: one SELECT that gives 4 rows, with the columns test, allowed, found and result. result is PASS when found is
  not more than allowed, and FAIL when it is more.
  The names in test are: repeated keys, missing rows, difference in percent, age in hours. The limits are those of refunds.md.
  Each row is compared alone. It compares report.monthly_refunds with finance.closed_months, and it reads the row monthly_refunds of shop.loads.
  The time comes from outside, as in accept.sql. Try it with:
  psql -d delivery -f refundbuild.sql
  psql -d delivery -v now='2026-12-01 10:00' -f refundtest.sql
- The checker gives your tests good reports and bad ones. A good one must pass, and each bad one must fail in the right test.
- Commit everything in Git. Then ask the checker: python ../check_spec.py --part 2
"""

project = {"tables.sql": TABLES, "sales.sql": SALES, "week.sql": WEEK, "fresh.sql": FRESH, "build.sql": BUILD, "refundbuild.sql": REFUNDBUILD, "sources.py": SOURCES,
           "spec.md": "# Weekly sales by branch\n", "map.csv": "target,source,rule,known\n",
           "accept.sql": "-- The tests of spec.md: psql -d delivery -v now='2026-12-19 09:00' -f accept.sql\n",
           "refunds.md": "# Monthly refunds by branch and reason\n", "refundmap.csv": "target,source,rule,known\n",
           "refundtest.sql": "-- The tests of refunds.md: psql -d delivery -v now='2026-12-01 10:00' -f refundtest.sql\n", "TASK.md": TASK}

if (HERE / "shop-spec").exists():
    print("STOPPED: shop-spec is already here. Nothing was changed.")
    sys.exit(1)

(HERE / "shop-spec").mkdir()
for name, text in project.items():
    (HERE / "shop-spec" / name).write_text(text, encoding="ascii", newline="\n")

print("Made : shop-spec")
print("Data : made up")
