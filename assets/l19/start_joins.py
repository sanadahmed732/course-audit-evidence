# Makes the folder of lecture nineteen: the payments that the bank sent, and the task.
# The customers and the orders are the ones that lecture eighteen left in the database shop.
# All data is made up. There is no password here: the connection is still pg.env of lecture seventeen.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

PAYMENTS = """-- The payments, as the bank sent them. You can run this file as often as you like.
-- order_id has no foreign key, on purpose: the bank may send a number that is not ours, or no number.
DROP TABLE IF EXISTS sales.payments;
CREATE TABLE sales.payments (
    payment_id integer PRIMARY KEY,
    order_id integer,
    paid_on date NOT NULL,
    amount numeric(10,2) NOT NULL CHECK (amount > 0)
);
INSERT INTO sales.payments (payment_id, order_id, paid_on, amount) VALUES
    (1, 12, '2026-11-29', 510.00),
    (2, 1, '2026-12-02', 250.00),
    (3, 4, '2026-12-09', 75.00),
    (4, 5, '2026-12-10', 625.00),
    (5, 5, '2026-12-10', 625.00),
    (6, 7, '2026-12-13', 480.00),
    (7, 9, '2026-12-15', 99.50),
    (8, 99, '2026-12-16', 60.00),
    (9, NULL, '2026-12-17', 320.00),
    (10, 10, '2026-12-17', 300.00);
"""

TASK = """# Shop joins: the task

Each question below is one file with one query. The columns come in the order that is written, with these names.
Before you run a file, say how many rows you expect, and which rows a join could drop or repeat.
Your files only read. The checker also runs them on other rows, with cases that shop does not have:
a customer whose orders are all old, a payment with no number, an order that is paid in two payments.
An answer that is right only on the rows you see does not pass.

Part one: customers and orders
- big_orders.sql: the orders of 300 or more, with the customer. order_id, name, amount. By order_id.
- every_customer.sql: every customer with every order. Who never ordered is there one time, with no order.
  customer_id, name, order_id, amount. By customer_id, then order_id.
- recent.sql: every customer, with the orders from 2026-12-10 on. Who has no order from that day on
  is there one time, with no order. customer_id, name, order_id, ordered_on. By customer_id, then order_id.
- owes_nothing.sql: the customers who have no unpaid order. Who never ordered is one of them.
  Each customer one time. customer_id, name. By customer_id.

Part two: with the payments of the bank
- payers.sql: every payment, with the name of the customer. payment_id, name, amount. By payment_id.
  When the payment belongs to no order of ours, name says unknown.
- both_sides.sql: every order and every payment, side by side. payment_id, order_id, state.
  order_id is our number, and when there is no order of ours, it is what the bank wrote.
  state says both, no payment or no order. By payment_id, then order_id. The rows with no payment come last.
- unknown_payments.sql: the payments that belong to no order of ours. payment_id, order_id, amount. By payment_id.
- same_day.sql: every two orders of the same day, each two one time, and the smaller number first.
  order_id, other_id, ordered_on. By order_id, then other_id.
- movements.sql: one list with every order and every payment. day, kind, amount. kind says order or payment.
  By day, then kind, then amount. Two payments that look the same are two rows.
- not_in_bank.sql: the orders that we call paid, and the bank sent no payment for. order_id. By order_id.
- part_paid.sql: the orders that we call not paid, and the bank sent a payment for. Each order one time.
  order_id. By order_id.
- Everything is committed in Git.
"""

project = {"payments.sql": PAYMENTS, "TASK.md": TASK}

if (HERE / "shop-joins").exists():
    print("STOPPED: shop-joins is already here. Nothing was changed.")
    sys.exit(1)

(HERE / "shop-joins").mkdir()
for name, text in project.items():
    (HERE / "shop-joins" / name).write_text(text, encoding="ascii", newline="\n")

print("Made : shop-joins")
print("Data : made up")
