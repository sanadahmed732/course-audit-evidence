# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-rows, with one mistake that is there on purpose.
#   python ../camera_rows.py 1   for cue 20
#   python ../camera_rows.py 2   for cue 21-P20
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-rows"

files = {
    "1": {
        "share.sql": """SELECT
    order_id,
    customer_id,
    amount,
    round(100 * amount / sum(amount) OVER (PARTITION BY customer_id), 1) AS share
FROM sales.orders
ORDER BY order_id;
""",
        "places.sql": """SELECT
    line_id,
    product,
    amount,
    row_number() OVER (PARTITION BY product ORDER BY amount DESC, line_id) AS number,
    rank() OVER (PARTITION BY product ORDER BY amount DESC) AS place,
    dense_rank() OVER (PARTITION BY product ORDER BY amount DESC) AS step
FROM sales.lines
ORDER BY product, number;
""",
        "above.sql": """WITH beside AS (
    SELECT order_id, customer_id, amount, avg(amount) OVER (PARTITION BY customer_id) AS average
    FROM sales.orders
)
SELECT b.order_id, c.name, b.amount, round(b.average, 2) AS average
FROM beside AS b
JOIN sales.customers AS c ON c.customer_id = b.customer_id
WHERE b.amount > b.average
ORDER BY b.order_id;
""",
        "paid.sql": """WITH numbered AS (
    SELECT
        customer_id, order_id, ordered_on, amount,
        row_number() OVER (PARTITION BY customer_id ORDER BY ordered_on DESC, order_id DESC) AS newest
    FROM sales.orders
    WHERE paid
)
SELECT c.customer_id, c.name, n.order_id, n.ordered_on, n.amount
FROM numbered AS n
JOIN sales.customers AS c ON c.customer_id = n.customer_id
WHERE n.newest = 1
ORDER BY c.customer_id;
""",
        "top.sql": """WITH sold AS (
    SELECT COALESCE(region, 'unknown') AS region, product, sum(amount) AS total
    FROM sales.lines
    GROUP BY COALESCE(region, 'unknown'), product
),
placed AS (
    SELECT region, product, total,
        row_number() OVER (PARTITION BY region ORDER BY total DESC, product) AS place
    FROM sold
)
SELECT region, product, total, place
FROM placed
WHERE place <= 2
ORDER BY region, place, product;
""",
    },
    "2": {
        "clean.sql": """WITH numbered AS (
    SELECT
        payment_id, order_id, amount,
        row_number() OVER (PARTITION BY payment_id ORDER BY sent_on DESC, line_id DESC) AS newest,
        count(*) OVER (PARTITION BY payment_id) AS times
    FROM sales.feed
)
SELECT payment_id, order_id, amount, times
FROM numbered
WHERE newest = 1
ORDER BY payment_id;
""",
        "days.sql": """WITH per_day AS (
    SELECT ordered_on, sum(amount) AS total
    FROM sales.orders
    GROUP BY ordered_on
)
SELECT
    ordered_on,
    total,
    sum(total) OVER (ORDER BY ordered_on ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running,
    round(avg(total) OVER (ORDER BY ordered_on ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS average
FROM per_day
ORDER BY ordered_on;
""",
        "gaps.sql": """WITH beside AS (
    SELECT
        customer_id, order_id, ordered_on,
        lag(ordered_on) OVER (PARTITION BY customer_id ORDER BY ordered_on, order_id) AS previous_on
    FROM sales.orders
)
SELECT customer_id, order_id, ordered_on, previous_on, ordered_on - previous_on AS days
FROM beside
ORDER BY customer_id, ordered_on, order_id;
""",
        "thirds.sql": """WITH totals AS (
    SELECT customer_id, sum(amount) AS total
    FROM sales.orders
    GROUP BY customer_id
)
SELECT customer_id, total, ntile(3) OVER (ORDER BY total DESC, customer_id) AS third
FROM totals
ORDER BY third, total DESC, customer_id;
""",
        "report.sql": """SELECT
    c.name,
    o.order_id,
    o.ordered_on,
    o.amount,
    rank() OVER (PARTITION BY o.customer_id ORDER BY o.amount DESC) AS place,
    sum(o.amount) OVER (PARTITION BY o.customer_id ORDER BY o.ordered_on) AS running,
    lag(o.amount) OVER (PARTITION BY o.customer_id ORDER BY o.ordered_on, o.order_id) AS previous,
    lead(o.amount) OVER (PARTITION BY o.customer_id ORDER BY o.ordered_on, o.order_id) AS next
FROM sales.orders AS o
JOIN sales.customers AS c ON c.customer_id = o.customer_id
ORDER BY o.customer_id, o.ordered_on, o.order_id;
""",
    },
}

if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-rows here.")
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
