# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-flow, with one mistake that is there on purpose.
#   python ../camera_flow.py 1   for cue 19
#   python ../camera_flow.py 2   for cue 24-P14
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-flow"

files = {
    "1": {
        "bank/extract.sql": r"""\copy (SELECT payment_id, order_id, paid_on, amount FROM sales.payments ORDER BY payment_id) TO 'lake/payments.csv' CSV HEADER
\copy (SELECT order_id, customer_id, ordered_on, amount, paid FROM sales.orders ORDER BY order_id) TO 'lake/orders.csv' CSV HEADER
""",
        "bank/load.sql": r"""BEGIN;
TRUNCATE raw.payments, raw.orders;
\copy raw.payments FROM 'lake/payments.csv' CSV HEADER
\copy raw.orders FROM 'lake/orders.csv' CSV HEADER
COMMIT;
""",
        "bank/transform.sql": r"""BEGIN;
DROP TABLE IF EXISTS mart.money;
CREATE TABLE mart.money AS
SELECT to_char(p.paid_on, 'YYYY-MM') AS month, sum(p.amount) AS received,
    sum(CASE WHEN o.order_id IS NULL THEN p.amount ELSE 0 END) AS unknown
FROM raw.payments AS p
JOIN raw.orders AS o ON o.order_id = p.order_id
GROUP BY to_char(p.paid_on, 'YYYY-MM');
COMMIT;
""",
        "bank/serve.sql": r"""SELECT month, received, unknown FROM mart.money ORDER BY month;
""",
        "path.csv": r"""step,reads,writes,file
extract,sales.payments sales.orders,lake/payments.csv lake/orders.csv,bank/extract.sql
load,lake/payments.csv lake/orders.csv,raw.payments raw.orders,bank/load.sql
transform,raw.payments raw.orders,mart.money,bank/transform.sql
serve,mart.money,accountant,bank/serve.sql
""",
    },
    "2": {
        "design.csv": r"""request,question,answer,why
manager,pace,streaming,streaming is faster
manager,order,ELT,I ask for something new
manager,store,warehouse,I compare three years
guard,pace,streaming,within 5 seconds
partner,pace,batch,every night
partner,order,ETL,card numbers may never leave the shop
customer,store,database,one order
photos,store,lake,Nobody has a question for them yet
""",
        "map.csv": r"""from,to,how
shop,lake,batch
lake,warehouse,batch
warehouse,manager,batch
till,guard,streaming
shop,clean,batch
clean,partner,batch
shop,customer,direct
camera,lake,batch
lake,archive,direct
""",
    },
}

if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-flow here.")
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
