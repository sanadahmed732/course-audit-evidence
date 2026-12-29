# Makes the folder of lecture eighteen: more rows for the two tables of lecture seventeen, and the task.
# All data is made up. There is no password here: the connection is still pg.env of lecture seventeen.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

FILL = """-- Empties the two tables of lecture seventeen, and fills them again with more rows.
-- The tables themselves do not change. You can run this file as often as you like.
DELETE FROM sales.orders;
DELETE FROM sales.customers;
INSERT INTO sales.customers (customer_id, name, card, joined_on) VALUES
    (1, 'Mona', '00017', '2026-11-02'),
    (2, 'Karim', '00023', '2026-11-15'),
    (3, 'Salma', NULL, '2026-12-01'),
    (4, 'Omar', '00031', '2026-12-03'),
    (5, 'nour', '00042', '2026-12-04'),
    (6, 'Hany ', NULL, '2026-12-06'),
    (7, 'Laila', '00058', '2026-12-10'),
    (8, 'Omar', '00064', '2026-12-14');
INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount, paid) VALUES
    (1, 1, '2026-12-01', 250.00, true),
    (2, 1, '2026-12-05', 99.50, false),
    (3, 2, '2026-12-07', 480.00, false),
    (4, 3, '2026-12-09', 75.00, true),
    (5, 4, '2026-12-09', 1250.00, true),
    (6, 2, '2026-12-11', 60.00, false),
    (7, 7, '2026-12-12', 480.00, true),
    (8, 1, '2026-12-14', 320.00, false),
    (9, 5, '2026-12-15', 99.50, true),
    (10, 4, '2026-12-16', 700.00, false),
    (11, 3, '2026-12-18', 45.00, true),
    (12, 2, '2026-11-28', 510.00, true);
"""

TASK = """# Shop queries: the task

Each question below is one file with one SELECT. The columns come in the order that is written, with these names.
Before you run a file, say how many rows you expect. Then look at two things: the row count, and the first row.
Your files only read. The checker also runs them on other rows, so an answer typed by hand does not pass.

Part one
- two_customers.sql: the orders of customers 3 and 4 that are paid. Every column. By order_id.
- top_three.sql: the three biggest orders. order_id, amount. The biggest first.
  When two amounts are the same, the smaller order_id comes first.
- two_weeks.sql: the orders from 2026-12-01 to 2026-12-14, both days in, with an amount over 90.
  order_id, ordered_on, amount. The oldest first. On the same day, the smaller order_id first.
- buyers.sql: the customers who ordered at least once, each one time. customer_id. The smallest first.
- discount.sql: the orders of 300 or more, with 10 percent off. order_id, amount, final.
  final has two digits after the point. The biggest final first, then the smaller order_id.

Part two
- no_card.sql: the customers with no card. customer_id, name. By customer_id.
- other_cards.sql: every customer whose card is not 00017. Who has no card is one of them.
  customer_id, name, card. By customer_id.
- sizes.sql: every order, with a size: small under 100, large from 500, and medium between them.
  order_id, amount, size. By order_id.
- names.sql: every customer, ready to print. customer_id, clean, card. By customer_id.
  clean is the name in small letters, with no spaces around it. card says no card when there is none.
- card_numbers.sql: the customers who have a card. customer_id, card_number. The biggest number first.
  card_number is the card as a whole number.
- months.sql: every order with its month, such as 2026-12. order_id, month. By month, then order_id.
- Everything is committed in Git.
"""

project = {"fill.sql": FILL, "TASK.md": TASK}

if (HERE / "shop-queries").exists():
    print("STOPPED: shop-queries is already here. Nothing was changed.")
    sys.exit(1)

(HERE / "shop-queries").mkdir()
for name, text in project.items():
    (HERE / "shop-queries" / name).write_text(text, encoding="ascii", newline="\n")

print("Made : shop-queries")
print("Data : made up")
