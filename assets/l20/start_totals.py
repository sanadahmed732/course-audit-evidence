# Makes the folder of lecture twenty: the lines of the orders, and the task.
# The customers, the orders and the payments are the ones that lectures eighteen and nineteen left in the database shop.
# All data is made up. There is no password here: the connection is still pg.env of lecture seventeen.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

LINES = """-- What is inside each order: the product, and the region it went to. You can run this file as often as you like.
-- The lines of an order add up to the amount of that order. Sometimes nobody wrote the region.
-- order_id has no foreign key, so that fill.sql of lecture eighteen can still empty the orders and fill them again.
DROP TABLE IF EXISTS sales.lines;
CREATE TABLE sales.lines (
    line_id integer PRIMARY KEY,
    order_id integer NOT NULL,
    product text NOT NULL,
    region text,
    amount numeric(10,2) NOT NULL CHECK (amount > 0)
);
INSERT INTO sales.lines (line_id, order_id, product, region, amount) VALUES
    (1, 1, 'Rice', 'Cairo', 150.00),
    (2, 1, 'Oil', 'Cairo', 100.00),
    (3, 2, 'Tea', 'Cairo', 99.50),
    (4, 3, 'Rice', 'Tanta', 300.00),
    (5, 3, 'Oil', 'Tanta', 180.00),
    (6, 4, 'Tea', 'Alex', 75.00),
    (7, 5, 'Rice', 'Alex', 900.00),
    (8, 5, 'Oil', 'Alex', 350.00),
    (9, 6, 'Tea', 'Tanta', 60.00),
    (10, 7, 'Rice', NULL, 480.00),
    (11, 8, 'Oil', 'Cairo', 320.00),
    (12, 9, 'Tea', NULL, 99.50),
    (13, 10, 'Rice', 'Alex', 450.00),
    (14, 10, 'Oil', 'Cairo', 250.00),
    (15, 11, 'Tea', 'Alex', 45.00),
    (16, 12, 'Rice', 'Tanta', 300.00),
    (17, 12, 'Tea', 'Tanta', 210.00);
"""

TASK = """# Shop totals: the task

Each question below is one file with one query. The columns come in the order that is written, with these names.
Before you run a file, say what one row of the answer stands for: a customer, a month, or something else.
Your files only read. The checker also runs them on other rows, with cases that shop does not have:
two customers with the same name, an order that is paid in two payments, months in two different years.
An answer that is right only on the rows you see does not pass. month is always written like 2026-12.

Part one: customers and orders
- months.sql: one row for each month. month, orders, total, average, smallest, biggest. By month.
  average has two digits after the point.
- month_paid.sql: one row for each month and paid. month, paid, orders, total. By month, then paid.
- customer_totals.sql: one row for each customer, also who never ordered. customer_id, name, orders, total.
  By customer_id. Who never ordered has 0 in orders and 0 in total.
- buyers.sql: how many different customers ordered in each month. month, buyers. By month.
- to_call.sql: the customers with two unpaid orders or more, that add up to 400 or more together.
  name, orders, owed. orders and owed are only about the unpaid orders. The biggest owed first, then by name.
  One row is one customer, and two customers may have the same name.

Part two: with the payments of the bank, and the lines of the orders
- over_average.sql: the orders that are bigger than the average of the paid orders. order_id, amount. By order_id.
- not_paid.sql: the orders that the bank sent no payment for. order_id, amount. By order_id.
- still_owed.sql: the orders that are not covered yet. order_id, amount, received, left_to_pay. By order_id.
  received is all the payments of that order together, and 0 when there is none.
  left_to_pay is amount minus received. Only the orders where it is more than 0.
- shares.sql: one row for each product. product, total, share. The biggest total first, then by product.
  share is the part of all sales, out of 100, with one digit after the point.
- report.sql: the sales by month, product and region. month, product, region, total.
  One row is one month, one product and one region. When nobody wrote the region, it says unknown.
  Only the rows with a total over the average total of all those rows. By month, then the biggest total first,
  then product, then region. Put the totals in one CTE, and use this CTE twice: for the rows and for the average.
- Everything is committed in Git.
"""

project = {"lines.sql": LINES, "TASK.md": TASK, ".gitignore": "*.csv\n"}

if (HERE / "shop-totals").exists():
    print("STOPPED: shop-totals is already here. Nothing was changed.")
    sys.exit(1)

(HERE / "shop-totals").mkdir()
for name, text in project.items():
    (HERE / "shop-totals" / name).write_text(text, encoding="ascii", newline="\n")

print("Made : shop-totals")
print("Data : made up")
