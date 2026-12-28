# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-joins, with one mistake that is there on purpose.
#   python ../camera_joins.py 1   for cue 20
#   python ../camera_joins.py 2   for cue 19-P20
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-joins"

files = {
    "1": {
        "big_orders.sql": """SELECT o.order_id, c.name, o.amount
FROM sales.orders AS o
JOIN sales.customers AS c ON c.customer_id = o.customer_id
WHERE o.amount >= 300
ORDER BY o.order_id;
""",
        "every_customer.sql": """SELECT c.customer_id, c.name, o.order_id, o.amount
FROM sales.customers AS c
LEFT JOIN sales.orders AS o ON o.customer_id = c.customer_id
ORDER BY c.customer_id, o.order_id;
""",
        "recent.sql": """SELECT c.customer_id, c.name, o.order_id, o.ordered_on
FROM sales.customers AS c
LEFT JOIN sales.orders AS o ON o.customer_id = c.customer_id
WHERE o.ordered_on >= '2026-12-10' OR o.order_id IS NULL
ORDER BY c.customer_id, o.order_id;
""",
        "owes_nothing.sql": """SELECT c.customer_id, c.name
FROM sales.customers AS c
LEFT JOIN sales.orders AS o ON o.customer_id = c.customer_id AND NOT o.paid
WHERE o.order_id IS NULL
ORDER BY c.customer_id;
""",
    },
    "2": {
        "payers.sql": """SELECT p.payment_id, COALESCE(c.name, 'unknown') AS name, p.amount
FROM sales.payments AS p
LEFT JOIN sales.orders AS o ON o.order_id = p.order_id
LEFT JOIN sales.customers AS c ON c.customer_id = o.customer_id
ORDER BY p.payment_id;
""",
        "both_sides.sql": """SELECT
    p.payment_id,
    COALESCE(o.order_id, p.order_id) AS order_id,
    CASE
        WHEN p.payment_id IS NULL THEN 'no payment'
        WHEN o.order_id IS NULL THEN 'no order'
        ELSE 'both'
    END AS state
FROM sales.orders AS o
FULL JOIN sales.payments AS p ON p.order_id = o.order_id
ORDER BY p.payment_id, o.order_id;
""",
        "unknown_payments.sql": """SELECT p.payment_id, p.order_id, p.amount
FROM sales.payments AS p
LEFT JOIN sales.orders AS o ON o.order_id = p.order_id
WHERE o.order_id IS NULL
ORDER BY p.payment_id;
""",
        "same_day.sql": """SELECT a.order_id, b.order_id AS other_id, a.ordered_on
FROM sales.orders AS a
JOIN sales.orders AS b ON b.ordered_on = a.ordered_on AND a.order_id < b.order_id
ORDER BY a.order_id, other_id;
""",
        "movements.sql": """SELECT ordered_on AS day, 'order' AS kind, amount
FROM sales.orders
UNION ALL
SELECT paid_on, 'payment', amount
FROM sales.payments
ORDER BY day, kind, amount;
""",
        "not_in_bank.sql": """SELECT order_id
FROM sales.orders
WHERE paid
EXCEPT
SELECT order_id
FROM sales.payments
ORDER BY order_id;
""",
        "part_paid.sql": """SELECT o.order_id
FROM sales.orders AS o
JOIN sales.payments AS p ON p.order_id = o.order_id
WHERE NOT o.paid
ORDER BY o.order_id;
""",
    },
}

if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-joins here.")
    sys.exit(1)
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
if sys.argv[1] == "2":
    for command in (["git", "add", "."], ["git", "commit", "-m", "Answer part two"]):
        done = subprocess.run(command, cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
        if done.returncode:
            print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
            sys.exit(1)
print("Ready to record")
