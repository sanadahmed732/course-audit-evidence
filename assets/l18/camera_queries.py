# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-queries, with one mistake that is there on purpose.
#   python ../camera_queries.py 1   for cue 20
#   python ../camera_queries.py 2   for cue 18-P20
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-queries"

files = {
    "1": {
        "two_customers.sql": """SELECT *
FROM sales.orders
WHERE customer_id IN (3, 4) AND paid
ORDER BY order_id;
""",
        "top_three.sql": """SELECT order_id, amount
FROM sales.orders
LIMIT 3;
""",
        "two_weeks.sql": """SELECT order_id, ordered_on, amount
FROM sales.orders
WHERE ordered_on BETWEEN '2026-12-01' AND '2026-12-14' AND amount > 90
ORDER BY ordered_on, order_id;
""",
        "buyers.sql": """SELECT DISTINCT customer_id
FROM sales.orders
ORDER BY customer_id;
""",
        "discount.sql": """SELECT order_id, amount, round(amount * 0.90, 2) AS final
FROM sales.orders
WHERE amount >= 300
ORDER BY final DESC, order_id;
""",
    },
    "2": {
        "no_card.sql": """SELECT customer_id, name
FROM sales.customers
WHERE card IS NULL
ORDER BY customer_id;
""",
        "other_cards.sql": """SELECT customer_id, name, card
FROM sales.customers
WHERE card <> '00017'
ORDER BY customer_id;
""",
        "sizes.sql": """SELECT
    order_id,
    amount,
    CASE
        WHEN amount < 100 THEN 'small'
        WHEN amount < 500 THEN 'medium'
        ELSE 'large'
    END AS size
FROM sales.orders
ORDER BY order_id;
""",
        "names.sql": """SELECT
    customer_id,
    lower(trim(name)) AS clean,
    COALESCE(card, 'no card') AS card
FROM sales.customers
ORDER BY customer_id;
""",
        "card_numbers.sql": """SELECT customer_id, CAST(card AS integer) AS card_number
FROM sales.customers
WHERE card IS NOT NULL
ORDER BY card_number DESC;
""",
        "months.sql": """SELECT order_id, to_char(ordered_on, 'YYYY-MM') AS month
FROM sales.orders
ORDER BY month, order_id;
""",
    },
}

if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-queries here.")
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
