# Makes the folder of lecture twenty-two: a way back, a way to cut a connection, and the task.
# The tables and the rows are the ones that lectures seventeen to twenty-one left in the database shop.
# All data is made up. There is no password here: the connection is still pg.env of lecture seventeen.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

BACK = r"""-- Brings shop back to where lectures eighteen to twenty-one left it. You can run this file as often as you like.
-- It is one transaction too: either all of shop comes back, or nothing changes.
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP TABLE IF EXISTS sales.daily, sales.months;
\ir ../../18/shop-queries/fill.sql
\ir ../../19/shop-joins/payments.sql
\ir ../../20/shop-totals/lines.sql
\ir ../../21/shop-rows/feed.sql
COMMIT;
\echo shop is back
"""

KILL = """-- Cuts the connection of every other window that is asleep in shop, as if its cable was pulled out.
-- Only for this lecture: on a server at work, ask first.
SELECT count(pg_terminate_backend(pid)) AS cut
FROM pg_stat_activity
WHERE datname = current_database() AND query LIKE '%pg_sleep%' AND pid <> pg_backend_pid();
"""

TASK = """# Shop safe: the task

Each file below is a change, or a report. Try it on shop as often as you like: psql -f back.sql brings shop back.
The checker never touches shop. It makes a new database, runs your file there, and compares before and after.
It also makes things go wrong on purpose: a table that refuses the change, and a connection that dies in the middle.
After that, nothing of your change may be left. And it uses rows that shop does not have.

Part one: all of it, or nothing
- pay.sql: customer 2 pays all of order 3, on 2026-12-20. Two tables change: one new row in sales.payments,
  and the order becomes paid. payment_id is one more than the biggest payment_id.
  The amount is the amount of the order: take it from sales.orders, do not type it.
- cancel.sql: order 8 is cancelled. Its rows in sales.lines go, and its row in sales.orders goes. An order may have
  one line or many. The payments stay.
- undo.sql: what if every unpaid order was 10 percent cheaper? Change the amounts, show one row with one column,
  total, the sum of all the orders, with two digits after the point. Then take the change back.
  Really change the table first: the checker can see that.

Part two: again and again, and with others at the same time
- load.sql: brings sales.feed into sales.payments, and then marks the orders, in one transaction.
  Every payment in the feed goes in as it was sent last. A payment that is not there yet is added, with sent_on as paid_on.
  A payment that is there gets the new order_id and amount, and keeps its paid_on. No payment is removed.
  Then every order whose payments together reach its amount becomes paid. A paid order stays paid.
  When the file runs again, nothing more changes.
- months.sql: a table that is ready to read. It makes sales.months if it is not there: month, orders, total.
  month is written like 2026-12, and there is one row for each month. It fills the table from sales.orders.
  When an order comes in or changes, and the file runs again, the rows are right again, and no month is there twice.
- same.sql: two queries that must agree. The first shows one row, total: the sum of all the orders.
  The second shows customer_id and total for each customer who ordered, by customer_id.
  Another window may add an order between the two, and they must still agree.
- Everything is committed in Git.
"""

project = {"back.sql": BACK, "kill.sql": KILL, "TASK.md": TASK}

if (HERE / "shop-safe").exists():
    print("STOPPED: shop-safe is already here. Nothing was changed.")
    sys.exit(1)

(HERE / "shop-safe").mkdir()
for name, text in project.items():
    (HERE / "shop-safe" / name).write_text(text, encoding="ascii", newline="\n")

print("Made : shop-safe")
print("Data : made up")
