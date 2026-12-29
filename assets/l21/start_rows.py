# Makes the folder of lecture twenty-one: what the bank sent, and the task.
# The customers, the orders and the lines are the ones that lectures eighteen and twenty left in the database shop.
# All data is made up. There is no password here: the connection is still pg.env of lecture seventeen.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

FEED = """-- What the bank sent, line by line. You can run this file as often as you like.
-- The bank may send the same payment again, sometimes with a correction. The last line that was sent is the right one.
-- Two payments are the same payment only when payment_id is the same.
DROP TABLE IF EXISTS sales.feed;
CREATE TABLE sales.feed (
    line_id integer PRIMARY KEY,
    payment_id integer NOT NULL,
    order_id integer,
    amount numeric(10,2) NOT NULL CHECK (amount > 0),
    sent_on date NOT NULL
);
INSERT INTO sales.feed (line_id, payment_id, order_id, amount, sent_on) VALUES
    (1, 1, 12, 510.00, '2026-12-18'),
    (2, 2, 1, 250.00, '2026-12-18'),
    (3, 3, 4, 75.00, '2026-12-18'),
    (4, 4, 5, 625.00, '2026-12-18'),
    (5, 5, 5, 625.00, '2026-12-18'),
    (6, 6, 7, 480.00, '2026-12-18'),
    (7, 7, 9, 99.50, '2026-12-18'),
    (8, 8, 99, 60.00, '2026-12-18'),
    (9, 9, NULL, 320.00, '2026-12-18'),
    (10, 10, 10, 300.00, '2026-12-18'),
    (11, 4, 5, 625.00, '2026-12-18'),
    (12, 8, 6, 60.00, '2026-12-19'),
    (13, 9, 8, 320.00, '2026-12-20');
"""

TASK = """# Shop rows: the task

Each question below is one file with one query. The columns come in the order that is written, with these names.
Before you run a file, say who the neighbours of a row are: the same customer, the same region, or all the rows.
Your files only read. The checker also runs them on other rows, with cases that shop does not have:
two customers with the same name, one customer with two orders on the same day, two products with the same total.
An answer that is right only on the rows you see does not pass.

Part one: a row and its place
- share.sql: every order, and its part of all the orders of the same customer. order_id, customer_id, amount, share.
  share is out of 100, with one digit after the point. By order_id.
- places.sql: every line of the orders, among the lines of the same product, the biggest amount first,
  with three numbers. line_id, product, amount, number, place, step. By product, then number.
  number never repeats: when two amounts are equal, the smaller line_id comes first.
  place is the same for equal amounts, and then a place is left out. step is the same too, and nothing is left out.
- above.sql: the orders that are bigger than the average of the same customer. order_id, name, amount, average.
  average has two digits after the point. By order_id.
- paid.sql: the last paid order of each customer. customer_id, name, order_id, ordered_on, amount. By customer_id.
  When a customer has two on the same day, the last one is the one with the bigger order_id.
  Who never paid is not there.
- top.sql: the products in the first two places of each region, by total sales. region, product, total, place.
  When nobody wrote the region, it says unknown. Equal totals share the place, and the next place is left out.
  By region, then place, then product.

Part two: a row, the one before, and the one after
- clean.sql: every payment of the bank one time, as it was sent last. payment_id, order_id, amount, times.
  When one payment was sent two times on the same day, the last one is the one with the bigger line_id.
  times is how many times the bank sent this payment. By payment_id.
- days.sql: one row for each day with orders. ordered_on, total, running, average. By ordered_on.
  running is the total of all days up to this one. average is over this row and the two rows before it,
  with two digits after the point.
- gaps.sql: every order, and the order before it of the same customer. customer_id, order_id, ordered_on, previous_on, days.
  days is from previous_on to ordered_on. Both are empty for the first order of a customer.
  By customer_id, then ordered_on, then order_id.
- thirds.sql: the customers who ordered, the biggest total first, in three groups as equal as possible.
  customer_id, total, third. Equal totals: the smaller customer_id first. By third, then the biggest total, then customer_id.
- report.sql: every order among the orders of its customer. name, order_id, ordered_on, amount, place, running,
  previous, next. place is by amount inside the customer, the biggest is 1, and equal amounts share the place.
  running is the total of this customer up to this row. previous and next are the amounts of the order before
  and the order after of the same customer, and empty when there is none.
  By customer_id, then ordered_on, then order_id. The running total takes one row at a time, also on a day with two orders.
  Use OVER for the numbers.
- Everything is committed in Git.
"""

project = {"feed.sql": FEED, "TASK.md": TASK}

if (HERE / "shop-rows").exists():
    print("STOPPED: shop-rows is already here. Nothing was changed.")
    sys.exit(1)

(HERE / "shop-rows").mkdir()
for name, text in project.items():
    (HERE / "shop-rows" / name).write_text(text, encoding="ascii", newline="\n")

print("Made : shop-rows")
print("Data : made up")
