# Makes the folder of lecture twenty-seven: a shop that forgets, the ready files, and the task.
# It uses its own database, history. It never touches shop, warehouse, tanta or star. The connection is still the pg.env of lecture seventeen.
# All data is made up. There is no password in this file.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

SHOP = r"""-- The shop at the end of November. It knows only today: a change is written over the old value.
-- It makes sales again and empties mart, so everything starts from the first day: psql -d history -f shop.sql
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP SCHEMA IF EXISTS sales, mart CASCADE;
CREATE SCHEMA sales;
CREATE SCHEMA mart;
-- changed_on is the day on which something in the row last changed. A customer with no level has NULL.
CREATE TABLE sales.customers (customer_id integer PRIMARY KEY, name text NOT NULL, area text NOT NULL, level text, changed_on date NOT NULL);
-- The orders come from another program, so nothing here promises that the customer is known.
CREATE TABLE sales.orders (order_id integer PRIMARY KEY, customer_id integer NOT NULL, ordered_on date NOT NULL, amount numeric(10,2) NOT NULL);
INSERT INTO sales.customers VALUES (1, 'Mona', 'East', 'Regular', '2026-10-01'), (2, 'Krim', 'West', NULL, '2026-10-01'),
    (3, 'Salma', 'East', 'Gold', '2026-10-01'), (4, 'Omar', 'Center', NULL, '2026-10-01');
INSERT INTO sales.orders VALUES (101, 1, '2026-11-05', 100.00), (102, 2, '2026-11-12', 200.00), (103, 3, '2026-11-20', 150.00), (104, 4, '2026-11-28', 80.00);
COMMIT;
\echo the shop is at the end of November
"""

MOVE = r"""-- December in the shop. Mona moves, a name is spelled right, and Omar gets a level. The shop writes over the old values.
\set QUIET on
\set ON_ERROR_STOP on
BEGIN;
UPDATE sales.customers SET area = 'West', changed_on = '2026-12-10' WHERE customer_id = 1;
UPDATE sales.customers SET name = 'Karim', changed_on = '2026-12-11' WHERE customer_id = 2;
UPDATE sales.customers SET level = 'Gold', changed_on = '2026-12-12' WHERE customer_id = 4;
INSERT INTO sales.orders VALUES (105, 1, '2026-12-05', 120.00), (106, 1, '2026-12-10', 90.00), (107, 2, '2026-12-16', 60.00), (108, 3, '2026-12-18', 70.00)
ON CONFLICT DO NOTHING;
COMMIT;
\echo the shop is in December
"""

TYPE_ONE = r"""-- The customers of today. A new value is written over the old one.
\set QUIET on
SET client_min_messages = warning;
CREATE TABLE IF NOT EXISTS mart.customer_now (customer_id integer PRIMARY KEY, customer text NOT NULL, area text NOT NULL);
INSERT INTO mart.customer_now (customer_id, customer, area)
SELECT customer_id, name, area FROM sales.customers
ON CONFLICT (customer_id) DO UPDATE SET customer = EXCLUDED.customer, area = EXCLUDED.area;
\echo customer_now is written
"""

NOW = """-- The report of November, with the area that each customer has today.
SELECT c.area, sum(o.amount) AS november
FROM sales.orders AS o
JOIN mart.customer_now AS c ON c.customer_id = o.customer_id
WHERE o.ordered_on >= '2026-11-01' AND o.ordered_on < '2026-12-01'
GROUP BY c.area
ORDER BY c.area;
"""

THEN = """-- The report of November, with the area that each customer had on the day of the order.
SELECT d.area, sum(o.amount) AS november
FROM sales.orders AS o
JOIN mart.dim_customer AS d ON d.customer_id = o.customer_id AND o.ordered_on >= d.valid_from AND o.ordered_on < d.valid_to
WHERE o.ordered_on >= '2026-11-01' AND o.ordered_on < '2026-12-01'
GROUP BY d.area
ORDER BY d.area;
"""

REPLAY = r"""-- Plays the two months again, with your own dim.sql and load.sql. This works only because the shop here is made up.
-- A real shop does not go back to November, so a real history is never dropped.
\i shop.sql
\i dim.sql
\i load.sql
\i type_one.sql
\i move.sql
\i load.sql
\i type_one.sql
\echo both months are loaded
"""

LATE_ORDER = r"""-- An order of 3 December that arrives on 20 December. The phone of the driver was off.
\set QUIET on
INSERT INTO sales.orders VALUES (109, 1, '2026-12-03', 40.00) ON CONFLICT DO NOTHING;
\echo order 109 arrived
"""

APP_ORDER = r"""-- An order from the app. Its customer is number 5, and the shop does not know her yet.
\set QUIET on
INSERT INTO sales.orders VALUES (110, 5, '2026-12-21', 55.00) ON CONFLICT DO NOTHING;
\echo order 110 arrived
"""

NEW_CUSTOMER = r"""-- Customer 5 arrives, two days after her order.
\set QUIET on
INSERT INTO sales.customers VALUES (5, 'Huda', 'Center', 'Regular', '2026-12-23') ON CONFLICT DO NOTHING;
\echo customer 5 arrived
"""

LATE_MOVE = r"""-- Salma moved on 12 December, and the shop writes it on 24 December. Her order of 18 December is loaded already.
\set QUIET on
UPDATE sales.customers SET area = 'Center', changed_on = '2026-12-12' WHERE customer_id = 3;
\echo the move of customer 3 arrived
"""

AS_WAS = """-- Each order in the area that its customer had on that day: the key is enough.
SELECT to_char(f.day, 'YYYY-MM') AS month, d.area, sum(f.amount) AS sales
FROM mart.fact_orders AS f
JOIN mart.dim_customer AS d ON d.customer_key = f.customer_key
GROUP BY month, d.area
ORDER BY month, d.area;
"""

AS_IS = """-- Each order in the area that its customer has today: from the key to the number of the customer, and from there to the current version.
SELECT to_char(f.day, 'YYYY-MM') AS month, c.area, sum(f.amount) AS sales
FROM mart.fact_orders AS f
JOIN mart.dim_customer AS d ON d.customer_key = f.customer_key
JOIN mart.dim_customer AS c ON c.customer_id = d.customer_id AND c.is_current
GROUP BY month, c.area
ORDER BY month, c.area;
"""

TYPES = """change,type
the name had a spelling mistake,
the customer moved and the reports go by area,
the level went from Regular to Gold and the owner compares levels by month,
the date of birth was typed wrong,
the customer has a new phone number and no report asks for it,
a product went to another category and the old reports must stay as they were,
"""

TASK = """# Shop history: the task

Part one: the level gets a history too
The owner asks: how much did the Gold customers buy in November? A customer who is Gold today was maybe not Gold then.
- types.csv: write 1 or 2 in type. 1 writes over the old value, and 2 keeps it in a version of its own.
- dim.sql: mart.dim_customer gets one more column, level, of the type text. It can be empty: some customers have no level.
  The other columns stay as in the lecture: customer_key, customer_id, customer, area, valid_from, valid_to, is_current.
  The table itself refuses two current versions of one customer.
- load.sql: one file for the first night and for every night after it.
  - A new name is written over the old one, in all the versions of the customer. It opens no version.
  - A new area or a new level closes the current version and opens a new one. Both in one night make one version.
  - valid_from is the first day of the version. valid_to is the first day that is not in it: the changed_on of the next one.
    The current version has 9999-12-31 in valid_to.
  - A level can come from nothing, and it can go away.
  - A second run changes nothing. A run that stops halfway leaves nothing half done.

Part two: things that arrive late
It starts from the files of part one, and from what the second part of the lecture adds to load.sql.
- load.sql: a customer whose area is Not known yet is a placeholder. When the real customer arrives, the same row is filled,
  with the same customer_key. It opens no version.
- timeline.sql: customer_id, valid_to, next_from. One SELECT on mart.dim_customer that shows each version
  whose valid_to is not the valid_from of the next version of that customer. next_from is that valid_from.
  Order it by customer_id and valid_to. A healthy table shows no rows.
- repoint.sql: one UPDATE on mart.fact_orders. Run late_move.sql and load.sql first: Salma moved on 12 December, and
  we heard of it late. After repoint.sql each order stands on the version of its own day, and no other order moves.
  Nothing else in the row changes, and a second run changes nothing.
- Everything is committed in Git.
"""

project = {"shop.sql": SHOP, "move.sql": MOVE, "type_one.sql": TYPE_ONE, "now.sql": NOW, "then.sql": THEN, "replay.sql": REPLAY,
           "late_order.sql": LATE_ORDER, "app_order.sql": APP_ORDER, "new_customer.sql": NEW_CUSTOMER, "late_move.sql": LATE_MOVE,
           "as_was.sql": AS_WAS, "as_is.sql": AS_IS, "types.csv": TYPES, "TASK.md": TASK}

if (HERE / "shop-history").exists():
    print("STOPPED: shop-history is already here. Nothing was changed.")
    sys.exit(1)

(HERE / "shop-history").mkdir()
for name, text in project.items():
    (HERE / "shop-history" / name).write_text(text, encoding="ascii", newline="\n")

print("Made : shop-history")
print("Data : made up")
