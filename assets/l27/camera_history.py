# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-history, with one mistake that is there on purpose, and commits them.
#   python ../camera_history.py 1   for cue 18
#   python ../camera_history.py 2   for cue 27-P15
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-history"

files = {
    "1": {
        "types.csv": r"""change,type
the name had a spelling mistake,1
the customer moved and the reports go by area,2
the level went from Regular to Gold and the owner compares levels by month,2
the date of birth was typed wrong,1
the customer has a new phone number and no report asks for it,1
a product went to another category and the old reports must stay as they were,2
""",
        "dim.sql": r"""DROP TABLE IF EXISTS mart.dim_customer CASCADE;
CREATE TABLE mart.dim_customer (
    customer_key integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id integer NOT NULL,
    customer text NOT NULL,
    area text NOT NULL,
    level text,
    valid_from date NOT NULL,
    valid_to date NOT NULL DEFAULT '9999-12-31',
    is_current boolean NOT NULL DEFAULT true,
    CHECK (valid_from < valid_to)
);
CREATE UNIQUE INDEX one_current ON mart.dim_customer (customer_id) WHERE is_current;
""",
        "load.sql": r"""BEGIN;
UPDATE mart.dim_customer AS d
SET customer = s.name
FROM sales.customers AS s
WHERE s.customer_id = d.customer_id AND s.name <> d.customer;
UPDATE mart.dim_customer AS d
SET valid_to = s.changed_on, is_current = false
FROM sales.customers AS s
WHERE s.customer_id = d.customer_id AND d.is_current AND (s.area <> d.area OR s.level <> d.level);
INSERT INTO mart.dim_customer (customer_id, customer, area, level, valid_from)
SELECT s.customer_id, s.name, s.area, s.level, s.changed_on
FROM sales.customers AS s
WHERE NOT EXISTS (SELECT 1 FROM mart.dim_customer AS d WHERE d.customer_id = s.customer_id AND d.is_current)
ORDER BY s.customer_id;
COMMIT;
""",
    },
    "2": {
        "timeline.sql": r"""WITH steps AS (
    SELECT customer_id, valid_to, lead(valid_from) OVER (PARTITION BY customer_id ORDER BY valid_from) AS next_from
    FROM mart.dim_customer
)
SELECT customer_id, valid_to, next_from
FROM steps
WHERE valid_to <> next_from
ORDER BY customer_id, valid_to;
""",
        "repoint.sql": r"""UPDATE mart.fact_orders AS f
SET customer_key = d.customer_key
FROM sales.orders AS o
JOIN mart.dim_customer AS d ON d.customer_id = o.customer_id
    AND d.is_current
WHERE o.order_id = f.order_id AND f.customer_key <> d.customer_key;
""",
    },
}
messages = {"1": "Give the level a history", "2": "Answer part two"}


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)


if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-history here.")
    sys.exit(1)
git("add", ".")
git("commit", "--allow-empty", "-m", "Keep the work of the lecture")
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
