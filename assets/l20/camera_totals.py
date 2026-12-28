# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-totals, with one mistake that is there on purpose.
#   python ../camera_totals.py 1   for cue 20
#   python ../camera_totals.py 2   for cue 20-P19
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-totals"

files = {
    "1": {
        "months.sql": """SELECT
    to_char(ordered_on, 'YYYY-MM') AS month,
    count(*) AS orders,
    sum(amount) AS total,
    round(avg(amount), 2) AS average,
    min(amount) AS smallest,
    max(amount) AS biggest
FROM sales.orders
GROUP BY month
ORDER BY month;
""",
        "month_paid.sql": """SELECT to_char(ordered_on, 'YYYY-MM') AS month, paid, count(*) AS orders, sum(amount) AS total
FROM sales.orders
GROUP BY month, paid
ORDER BY month, paid;
""",
        "customer_totals.sql": """SELECT
    c.customer_id,
    c.name,
    count(o.order_id) AS orders,
    COALESCE(sum(o.amount), 0) AS total
FROM sales.customers AS c
LEFT JOIN sales.orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.name
ORDER BY c.customer_id;
""",
        "buyers.sql": """SELECT to_char(ordered_on, 'YYYY-MM') AS month, count(DISTINCT customer_id) AS buyers
FROM sales.orders
GROUP BY month
ORDER BY month;
""",
        "to_call.sql": """SELECT c.name, count(*) AS orders, sum(o.amount) AS owed
FROM sales.customers AS c
JOIN sales.orders AS o ON o.customer_id = c.customer_id
WHERE NOT o.paid
GROUP BY c.name
HAVING count(*) >= 2 AND sum(o.amount) >= 400
ORDER BY owed DESC, c.name;
""",
    },
    "2": {
        "over_average.sql": """SELECT order_id, amount
FROM sales.orders
WHERE amount > (SELECT avg(amount) FROM sales.orders WHERE paid)
ORDER BY order_id;
""",
        "not_paid.sql": """SELECT order_id, amount
FROM sales.orders
WHERE order_id NOT IN (SELECT order_id FROM sales.payments WHERE order_id IS NOT NULL)
ORDER BY order_id;
""",
        "still_owed.sql": """WITH received AS (
    SELECT order_id, sum(amount) AS total
    FROM sales.payments
    GROUP BY order_id
)
SELECT
    o.order_id,
    o.amount,
    COALESCE(r.total, 0) AS received,
    o.amount - COALESCE(r.total, 0) AS left_to_pay
FROM sales.orders AS o
LEFT JOIN received AS r ON r.order_id = o.order_id
WHERE o.amount > COALESCE(r.total, 0)
ORDER BY o.order_id;
""",
        "shares.sql": """SELECT
    product,
    sum(amount) AS total,
    round(100 * sum(amount) / (SELECT sum(amount) FROM sales.lines), 1) AS share
FROM sales.lines
GROUP BY product
ORDER BY total DESC, product;
""",
        "report.sql": """WITH sold AS (
    SELECT
        to_char(o.ordered_on, 'YYYY-MM') AS month,
        l.product,
        COALESCE(l.region, 'unknown') AS region,
        sum(l.amount) AS total
    FROM sales.lines AS l
    JOIN sales.orders AS o ON o.order_id = l.order_id
    GROUP BY month, l.product, l.region
)
SELECT month, product, region, total
FROM sold
WHERE total > 336.08
ORDER BY month, total DESC, product, region;
""",
    },
}

if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-totals here.")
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
