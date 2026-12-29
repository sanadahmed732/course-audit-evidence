# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-safe, with one mistake that is there on purpose.
#   python ../camera_safe.py 1   for cue 21
#   python ../camera_safe.py 2   for cue 22-P14
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-safe"

files = {
    "1": {
        "pay.sql": """INSERT INTO sales.payments (payment_id, order_id, paid_on, amount)
SELECT (SELECT max(payment_id) + 1 FROM sales.payments), order_id, '2026-12-20', amount
FROM sales.orders
WHERE order_id = 3;
UPDATE sales.orders SET paid = true WHERE order_id = 3;
""",
        "cancel.sql": """BEGIN;
DELETE FROM sales.lines WHERE order_id = 8;
DELETE FROM sales.orders WHERE order_id = 8;
COMMIT;
""",
        "undo.sql": """BEGIN;
UPDATE sales.orders SET amount = amount * 0.9 WHERE NOT paid;
SELECT sum(amount) AS total FROM sales.orders;
ROLLBACK;
""",
    },
    "2": {
        "load.sql": """BEGIN;
WITH numbered AS (
    SELECT payment_id, order_id, amount, sent_on,
        row_number() OVER (PARTITION BY payment_id ORDER BY sent_on DESC, line_id DESC) AS newest
    FROM sales.feed
)
UPDATE sales.payments AS p
SET order_id = n.order_id, amount = n.amount
FROM numbered AS n
WHERE n.newest = 1 AND n.payment_id = p.payment_id;
UPDATE sales.orders AS o
SET paid = true
WHERE NOT o.paid AND o.amount <= (SELECT sum(p.amount) FROM sales.payments AS p WHERE p.order_id = o.order_id);
COMMIT;
""",
        "months.sql": """BEGIN;
CREATE TABLE IF NOT EXISTS sales.months (
    month text PRIMARY KEY,
    orders integer NOT NULL,
    total numeric(10,2) NOT NULL
);
INSERT INTO sales.months (month, orders, total)
SELECT to_char(ordered_on, 'YYYY-MM'), count(*), sum(amount)
FROM sales.orders
GROUP BY to_char(ordered_on, 'YYYY-MM')
ON CONFLICT (month) DO UPDATE SET orders = EXCLUDED.orders, total = EXCLUDED.total;
COMMIT;
""",
        "same.sql": """BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT sum(amount) AS total FROM sales.orders;
SELECT customer_id, sum(amount) AS total FROM sales.orders GROUP BY customer_id ORDER BY customer_id;
COMMIT;
""",
    },
}

if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-safe here.")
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
