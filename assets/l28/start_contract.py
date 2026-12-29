# Makes the folder of lecture twenty-eight: the files that an app sends each night, the ready programs, and the task.
# It uses its own database, contract. It never touches the databases of the earlier lectures. The connection is still the pg.env of lecture seventeen.
# All data is made up: the names, the phone numbers and the card numbers are not real. There is no password in this file.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

HEAD = "order_id,ordered_on,branch,customer_id,customer,phone,amount,delivery_fee"
FEED = {
    "2026-12-01.csv": HEAD + """
1001,2026-12-01,Tanta,1,Mona,000-0001,100.00,20.00
1002,2026-12-01,Tanta,,,,150.00,0.00
1003,2026-12-01,Alex,2,Karim,000-0002,250.00,20.00
""",
    "2026-12-02.csv": HEAD + """
1004,2026-12-02,Alex,3,Salma,000-0003,200.00,25.00
1005,2026-12-02,Tanta,1,Mona,000-0001,90.00,20.00
1006,2026-12-02,Alex,,,,160.00,0.00
""",
    "2026-12-03.csv": """order_id,ordered_on,branch,customer_id,customer,phone,delivery_fee,amount
1007,2026-12-03,Tanta,4,Omar,000-0004,20.00,120.00
1008,2026-12-03,Tanta,1,Mona,000-0001,20.00,180.00
1009,2026-12-03,Alex,2,Karim,000-0002,20.00,180.00
""",
    "2026-12-04.csv": HEAD + """,coupon
1010,2026-12-04,Alex,3,Salma,000-0003,210.00,25.00,WINTER
1011,2026-12-04,Tanta,4,Omar,000-0004,90.00,20.00,
""",
    "2026-12-05.csv": """order_id,ordered_on,branch,customer_id,customer,phone,total,delivery_fee,coupon
1012,2026-12-05,Tanta,1,Mona,000-0001,140.00,20.00,WINTER
1013,2026-12-05,Alex,2,Karim,000-0002,60.00,20.00,
""",
    "2026-12-05-again.csv": HEAD + """,coupon,total
1012,2026-12-05,Tanta,1,Mona,000-0001,140.00,20.00,WINTER,140.00
1013,2026-12-05,Alex,2,Karim,000-0002,60.00,20.00,,60.00
""",
    "2026-12-06.csv": HEAD + """,coupon,total,card
1014,2026-12-06,Tanta,4,Omar,000-0004,75.00,20.00,,75.00,0000-0000-0000-0004
1015,2026-12-06,Alex,3,Salma,000-0003,125.00,25.00,,125.00,0000-0000-0000-0003
""",
    "2025-11-20.csv": HEAD + """
801,2025-11-20,Tanta,1,Mona,000-0001,110.00,20.00
802,2025-11-20,Alex,3,Salma,000-0003,90.00,25.00
""",
    "deliveries.csv": """delivery_id,order_id,branch,driver_id,driver,driver_phone,address,left_on,minutes,fee,door_note,rating
1,1001,Tanta,7,Hany,000-0107,1 Made Up Street,2026-12-01,35,20.00,,5
2,1003,Alex,,,,2 Made Up Street,2026-12-01,50,20.00,Third floor,4
3,1004,Alex,8,Adel,000-0108,3 Made Up Street,2026-12-02,42,25.00,Call 000-0203 at the door,
4,1005,Tanta,7,Hany,000-0107,1 Made Up Street,2026-12-02,28,20.00,,5
5,1007,Tanta,9,Samy,000-0109,4 Made Up Street,2026-12-03,31,20.00,Ask for Omar,3
6,1008,Tanta,7,Hany,000-0107,1 Made Up Street,2026-12-03,,20.00,,
""",
}

TABLES = r"""-- Makes three empty tables, and the deliveries of the last months. You can run this file as often as you like: psql -d contract -f tables.sql
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP SCHEMA IF EXISTS naive, landing CASCADE;
CREATE SCHEMA naive;
CREATE SCHEMA landing;
-- naive takes the columns of the file in the order in which they come.
CREATE TABLE naive.orders (order_id integer, ordered_on date, branch text, customer_id integer, customer text, phone text, amount numeric(10,2), delivery_fee numeric(10,2));
-- landing takes only what the gate let through. The last two columns say where each row came from.
CREATE TABLE landing.orders (order_id integer PRIMARY KEY, ordered_on date NOT NULL, branch text NOT NULL, customer_id integer, customer text, phone text,
    amount numeric(10,2) NOT NULL, delivery_fee numeric(10,2) NOT NULL, source_file text NOT NULL, contract_version integer NOT NULL);
COMMENT ON COLUMN landing.orders.source_file IS 'the file that the row came from';
COMMENT ON COLUMN landing.orders.contract_version IS 'the contract that let the row in';
CREATE TABLE landing.deliveries (delivery_id integer PRIMARY KEY, order_id integer NOT NULL, branch text NOT NULL, driver_id integer, left_on date NOT NULL,
    minutes integer, fee numeric(10,2) NOT NULL, rating integer);
INSERT INTO landing.deliveries VALUES (901, 701, 'Tanta', 7, '2026-07-14', 33, 20.00, 5), (902, 702, 'Alex', 8, '2026-09-10', 47, 25.00, 4), (903, 703, 'Alex', NULL, '2026-09-12', 55, 25.00, NULL),
    (904, 704, 'Tanta', 9, '2026-11-02', 29, 20.00, 5), (905, 705, 'Tanta', 7, '2026-12-01', 35, 20.00, 5);
COMMIT;
\echo the tables are ready
"""

NAIVE = r"""# Loads one file as it is, with no contract: bash naive.sh feed/2026-12-01.csv
psql -q -d contract -c "\copy naive.orders FROM '$1' WITH (FORMAT csv, HEADER)" && echo "loaded $1"
"""

LOAD = r"""# Takes one file through the gate, and loads what the gate let through: bash load.sh feed/2026-12-01.csv
# If the gate stops, nothing after it runs. If the same file comes again, its orders are written again, and not doubled.
set -e
python gate.py "$1"
columns=$(head -1 out/ready.csv | tr -d '\r')
version=$(python -c "import json; print(json.load(open('contract.json'))['version'])" | tr -d '\r')
psql -q -d contract -v ON_ERROR_STOP=1 <<SQL
BEGIN;
CREATE TEMP TABLE incoming ON COMMIT DROP AS SELECT * FROM landing.orders WITH NO DATA;
\copy incoming ($columns) FROM out/ready.csv WITH (FORMAT csv, HEADER)
DELETE FROM landing.orders WHERE order_id IN (SELECT order_id FROM incoming);
INSERT INTO landing.orders ($columns, source_file, contract_version) SELECT $columns, '$1', $version FROM incoming;
COMMIT;
SQL
echo "loaded $1"
"""

GATE = r"""# The gate: it compares one file with contract.json, and writes out/ready.csv only if the file keeps the promise.
#   python gate.py feed/2026-12-01.csv
# The rules are in rules.py. No value of a row is ever printed, because a value can be personal.
import csv
import json
import sys

from rules import look

with open("contract.json", encoding="utf-8") as file:
    fields = json.load(file)["fields"]
with open(sys.argv[1], encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)
    rows = list(reader)
    columns = reader.fieldnames
known = [field["name"] for field in fields]
names = [field["name"] for field in fields]
for column in columns:
    if column not in known:
        print(f"NEW    : {column} is not in the contract, so it stays out")
problems = look(fields, columns, rows)
if problems:
    print(f"STOPPED: {sys.argv[1]}")
    for problem in problems:
        print(f"         {problem}")
    sys.exit(1)
with open("out/ready.csv", "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, names, restval="", extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
print(f"OK     : {len(rows)} rows")
"""

SALES = """-- Sales and fees by day. Say which tables you mean: psql -d contract -v place=landing -f sales.sql
SELECT ordered_on, sum(amount) AS sales, sum(delivery_fee) AS fees
FROM :place.orders
GROUP BY ordered_on
ORDER BY ordered_on;
"""

DESCRIBE = r'''# Reads contract.json and writes out/comments.sql, so that the database says the same thing as the contract.
#   python describe.py
import json

with open("contract.json", encoding="utf-8") as file:
    contract = json.load(file)
about = f"{contract['source']}. Owner: {contract['owner']}. Contract {contract['version']}"
lines = [f"COMMENT ON TABLE landing.orders IS '{about}';"]
for field in contract["fields"]:
    if field.get("store"):
        days = field.get("keep_days")
        text = "personal" if field["personal"] else "not personal"
        text += f", emptied after {days} days" if days else ""
        text += f", in {field['unit']}" if "unit" in field else ""
        lines.append(f"COMMENT ON COLUMN landing.orders.{field['name']} IS '{text}';")
with open("out/comments.sql", "w", encoding="utf-8") as file:
    file.write("\\set QUIET on\n" + "\n".join(lines) + "\n")
print(f"{len(lines)} comments are in out/comments.sql")
'''

CATALOG = """-- What the database says about landing.orders: the table first, and then each column.
SELECT obj_description('landing.orders'::regclass) AS about_the_table;
SELECT column_name, data_type, col_description('landing.orders'::regclass, ordinal_position) AS about
FROM information_schema.columns
WHERE table_schema = 'landing' AND table_name = 'orders'
ORDER BY ordinal_position;
"""

KINDS = """change,kind
a new column arrives,
the branch is not sent any more,
amount is now called total,
amount is 120 EGP and no longer 120,
the columns come in another order,
amount is in piasters and no longer in pounds,
the coupon was optional and now it always comes,
the branch always came and now it can be empty,
"""

TASK = """# Shop contract: the task

What the words mean here
- required: the column always comes, and each line has a value in it. optional: the column can be missing, and a cell can be empty.
- We are the readers. A change is breaking when a program that reads the file, and trusts the old contract, can go wrong after it.
  Our gate finds a column by its name, and it leaves out a column that it does not know.

Part one: which change breaks us?
- kinds.csv: write compatible or breaking in kind.
- compare.py: python compare.py old.json new.json compares two versions of a contract, and prints one line for each difference:
  a word, the name of the field, and what happened to it. The word is OK or BREAKING. For example: BREAKING amount removed
  What can happen to a field:
    added      it is only in the new version
    removed    it is only in the old version
    type       its type is another one
    optional   it was required, and now it is optional
    required   it was optional, and now it is required
  A field can have two lines. If nothing changed, print nothing. The order of the lines does not matter.
  Decide yourself which ones are BREAKING. Think of the reader, and of a required and an optional field.
  If there is a BREAKING line, the program ends with 1. If not, it ends with 0.
- Everything is committed in Git.

Part two: a contract for a new source
The delivery team starts to send feed/deliveries.csv every night. Read it first: head feed/deliveries.csv
What they promise:
- Each delivery has a delivery_id, an order_id, a branch, an address, the day on which it left, and a fee in EGP.
- minutes is empty until the driver is back. rating is empty until the customer answers. The door note is often empty.
- Some deliveries go with a driver from outside: then driver_id, driver and driver_phone are empty.
What our reports ask for, and nothing else:
- The minutes and the rating by branch and by month. The fees by month. Each delivery next to its order.
- How many deliveries each driver_id had in the last 90 days.
1. deliveries.json: write the contract, in the shape of contract.json version 3.
   - source, owner, version 1, arrives, and fields: one for each column of the file.
   - name, type (integer, number, date or text), required, personal, store and keep_days for each field. unit where there is money.
   - store is true only if a report needs the field, or if it is the number of the delivery itself.
   - keep_days is a number for a personal field that we store, and null for all the others.
   - Each personal field has a why: a short sentence that says why we store it, or why we do not.
2. expire_drivers.sql: one UPDATE on landing.deliveries that empties driver_id when the delivery left more than 90 days ago.
   The day of today comes from outside: psql -d contract -v today=2026-12-23 -f expire_drivers.sql, and in the file it is :'today'.
   Day 90 still has its driver. No other column changes, and no row goes away.
3. Everything is committed in Git.
"""

IGNORE = "# The files of the app hold names and phone numbers, so they never go into Git.\nfeed/\nout/\n__pycache__/\n"

project = {"tables.sql": TABLES, "naive.sh": NAIVE, "load.sh": LOAD, "gate.py": GATE, "sales.sql": SALES, "describe.py": DESCRIBE, "catalog.sql": CATALOG,
           "kinds.csv": KINDS, ".gitignore": IGNORE, "TASK.md": TASK} | {"feed/" + name: text for name, text in FEED.items()}

if (HERE / "shop-contract").exists():
    print("STOPPED: shop-contract is already here. Nothing was changed.")
    sys.exit(1)

for name in ("shop-contract", "shop-contract/feed", "shop-contract/out"):
    (HERE / name).mkdir()
for name, text in project.items():
    (HERE / "shop-contract" / name).write_text(text, encoding="ascii", newline="\n")

print("Made : shop-contract")
print("Data : made up")
