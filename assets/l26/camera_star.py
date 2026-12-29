# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-star, with one mistake that is there on purpose, and commits them in the order that the task asks for.
#   python ../camera_star.py 1   for cue 19
#   python ../camera_star.py 2   for cue 26-P15
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-star"

files = {
    "1": {
        "grain.csv": r"""fact,one_row_is,key,measures
fact_sales,one product in one order,order_id product_key,quantity amount
fact_returns,one product in one slip,slip_id product_key,quantity amount pickup_fee
fact_pickups,one slip,slip_id,pickup_fee
""",
        "returns.sql": r"""BEGIN;
DROP TABLE IF EXISTS mart.fact_returns, mart.fact_pickups, mart.dim_reason;
CREATE TABLE mart.dim_reason (
    reason_key integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    reason_id integer NOT NULL UNIQUE,
    reason text NOT NULL
);
INSERT INTO mart.dim_reason (reason_id, reason) VALUES (0, 'Not written');
INSERT INTO mart.dim_reason (reason_id, reason) SELECT reason_id, reason FROM returned.reasons ORDER BY reason_id;
CREATE TABLE mart.fact_returns (
    slip_id integer NOT NULL,
    product_key integer NOT NULL REFERENCES mart.dim_product,
    day date NOT NULL REFERENCES mart.dim_day,
    customer_key integer NOT NULL REFERENCES mart.dim_customer,
    branch_key integer NOT NULL REFERENCES mart.dim_branch,
    reason_key integer NOT NULL REFERENCES mart.dim_reason,
    quantity integer NOT NULL,
    amount numeric(10,2) NOT NULL,
    pickup_fee numeric(10,2) NOT NULL,
    PRIMARY KEY (slip_id, product_key)
);
INSERT INTO mart.fact_returns (slip_id, product_key, day, customer_key, branch_key, reason_key, quantity, amount, pickup_fee)
SELECT l.slip_id, p.product_key, s.returned_on, c.customer_key, b.branch_key, r.reason_key, l.quantity, l.amount, s.pickup_fee
FROM returned.lines AS l
JOIN returned.slips AS s ON s.slip_id = l.slip_id
JOIN sales.orders AS o ON o.order_id = s.order_id
JOIN mart.dim_product AS p ON p.product_id = l.product_id
JOIN mart.dim_customer AS c ON c.customer_id = coalesce(o.customer_id, 0)
JOIN mart.dim_branch AS b ON b.branch_id = o.branch_id
JOIN mart.dim_reason AS r ON r.reason_id = coalesce(s.reason_id, 0);
CREATE TABLE mart.fact_pickups (
    slip_id integer PRIMARY KEY,
    day date NOT NULL REFERENCES mart.dim_day,
    customer_key integer NOT NULL REFERENCES mart.dim_customer,
    branch_key integer NOT NULL REFERENCES mart.dim_branch,
    reason_key integer NOT NULL REFERENCES mart.dim_reason,
    pickup_fee numeric(10,2) NOT NULL
);
INSERT INTO mart.fact_pickups (slip_id, day, customer_key, branch_key, reason_key, pickup_fee)
SELECT s.slip_id, s.returned_on, c.customer_key, b.branch_key, r.reason_key, s.pickup_fee
FROM returned.slips AS s
JOIN sales.orders AS o ON o.order_id = s.order_id
JOIN mart.dim_customer AS c ON c.customer_id = coalesce(o.customer_id, 0)
JOIN mart.dim_branch AS b ON b.branch_id = o.branch_id
JOIN mart.dim_reason AS r ON r.reason_id = coalesce(s.reason_id, 0);
COMMIT;
""",
    },
    "2": {
        "measures.csv": r"""measure,kind
amount of a sale,additive
delivery fee of an order,additive
stock on hand,semi-additive
price of one unit,non-additive
profit in percent,non-additive
money in the drawer at closing time,semi-additive
different customers of a day,non-additive
cost of a purchase,additive
""",
        "closing.sql": r"""WITH counts AS (
    SELECT d.month, p.product, f.on_hand,
        row_number() OVER (PARTITION BY d.month, f.branch_key, f.product_key ORDER BY f.day DESC) AS place
    FROM mart.fact_stock AS f
    JOIN mart.dim_day AS d ON d.day = f.day
    JOIN mart.dim_product AS p ON p.product_key = f.product_key
)
SELECT month, product, sum(on_hand) AS on_hand
FROM counts
WHERE place = 1
GROUP BY month, product
ORDER BY month, product;
""",
        "compare.sql": r"""WITH sold AS (
    SELECT d.month, p.category, sum(f.amount) AS amount
    FROM mart.fact_sales AS f
    JOIN mart.dim_day AS d ON d.day = f.day
    JOIN mart.dim_product AS p ON p.product_key = f.product_key
    GROUP BY d.month, p.category
), bought AS (
    SELECT d.month, p.category, sum(f.amount) AS amount
    FROM mart.fact_buys AS f
    JOIN mart.fact_sales AS s ON s.product_key = f.product_key
    JOIN mart.dim_day AS d ON d.day = f.day
    JOIN mart.dim_product AS p ON p.product_key = f.product_key
    GROUP BY d.month, p.category
)
SELECT coalesce(sold.month, bought.month) AS month, coalesce(sold.category, bought.category) AS category,
    coalesce(sold.amount, 0) AS sold, coalesce(bought.amount, 0) AS bought
FROM sold
FULL JOIN bought ON bought.month = sold.month AND bought.category = sold.category
ORDER BY 1, 2;
""",
    },
}
messages = {"grain.csv": "Say what one row is", "returns.sql": "Build the returns", "compare.sql": "Answer part two"}


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)


if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-star here.")
    sys.exit(1)
git("add", ".")
git("commit", "--allow-empty", "-m", "Keep the work of the lecture")
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
    if name in messages:
        git("add", "." if sys.argv[1] == "2" else name)
        git("commit", "-m", messages[name])
print("Ready to record")
