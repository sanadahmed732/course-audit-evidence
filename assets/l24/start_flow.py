# Makes the folder of lecture twenty-four: an empty warehouse, a till that sells, two ways to read it, and the task.
# The source is still the database shop of lecture seventeen, and the connection is still its pg.env.
# All data is made up. There is no password in this file.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

WAREHOUSE = r"""-- Empties the warehouse. You can run this file as often as you like: psql -d warehouse -f warehouse.sql
-- raw  : the rows as they came, with nothing added and nothing thrown away.
-- mart : tables that are ready for a person to read.
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP SCHEMA IF EXISTS raw, mart CASCADE;
CREATE SCHEMA raw;
CREATE SCHEMA mart;
CREATE TABLE raw.orders (order_id integer, customer_id integer, ordered_on date, amount numeric(10,2), paid boolean);
CREATE TABLE raw.lines (line_id integer, order_id integer, product text, region text, amount numeric(10,2));
CREATE TABLE raw.payments (payment_id integer, order_id integer, paid_on date, amount numeric(10,2));
CREATE TABLE raw.sales (sale_id integer, amount numeric(10,2));
CREATE TABLE mart.ready (month text, orders integer, total numeric(12,2));
COMMIT;
\echo warehouse is empty
"""

ETL = '''# ETL: takes the orders from the lake, makes them ready here, and writes only the ready rows.
import csv
from decimal import Decimal

months = {}
with open("lake/orders.csv", newline="", encoding="utf-8") as file:
    for order in csv.DictReader(file):
        orders, total = months.get(order["ordered_on"][:7], (0, Decimal("0")))
        months[order["ordered_on"][:7]] = (orders + 1, total + Decimal(order["amount"]))

with open("out/months.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file, lineterminator="\\n")
    writer.writerow(["month", "orders", "total"])
    for month in sorted(months):
        writer.writerow([month, *months[month]])
print(f"{len(months)} rows are ready in out/months.csv")
'''

TILL = '''# The till of the shop: six sales, one each second. Each sale is one line at the end of lake/events.jsonl.
#   python till.py         sells
#   python till.py --new   forgets the old sales first, and then sells
import json
import sys
import time
from pathlib import Path

EVENTS = Path("lake/events.jsonl")
if "--new" in sys.argv:
    EVENTS.write_bytes(b"")
    Path("out/position.txt").write_text("0", encoding="ascii")
number = EVENTS.read_bytes().count(b"\\n") if EVENTS.exists() else 0
for amount in ("120.00", "60.00", "1500.00", "75.50", "240.00", "99.00"):
    time.sleep(1)
    number += 1
    with EVENTS.open("ab") as file:
        file.write(json.dumps({"sale_id": number, "amount": amount, "at": time.time()}).encode() + b"\\n")
    print(f"sold {number:>3} {amount:>8}", flush=True)
'''

BATCH = '''# Batch: takes all the sales that came since the last time, together.
# out/position.txt holds the place where the reading stopped. stream.py uses the same file.
import json
import time
from decimal import Decimal
from pathlib import Path

EVENTS, POSITION = Path("lake/events.jsonl"), Path("out/position.txt")
position = int(POSITION.read_text(encoding="ascii")) if POSITION.exists() else 0
lines = EVENTS.read_bytes()[position:].splitlines()
sales = [json.loads(line) for line in lines]
for sale in sales:
    big = "  BIG" if Decimal(sale["amount"]) > 1000 else ""
    print(f"sale {sale['sale_id']:>3} {sale['amount']:>8}  seen {time.time() - sale['at']:5.1f} s after it was sold{big}")
POSITION.write_text(str(EVENTS.stat().st_size), encoding="ascii")
print(f"{len(sales)} sales, {sum(Decimal(sale['amount']) for sale in sales)} in all")
'''

STREAM = '''# Streaming: waits beside the till, and reads each sale when it comes. It stops after six.
#   python stream.py            six sales
#   python stream.py --sales 4  four sales
# out/position.txt holds the place where the reading stopped, so the next run goes on from there.
import argparse
import json
import time
from decimal import Decimal
from pathlib import Path

EVENTS, POSITION = Path("lake/events.jsonl"), Path("out/position.txt")
reader = argparse.ArgumentParser()
reader.add_argument("--sales", type=int, default=6)
left = reader.parse_args().sales

position = int(POSITION.read_text(encoding="ascii")) if POSITION.exists() else 0
print("waiting for a sale", flush=True)
while left:
    size = EVENTS.stat().st_size if EVENTS.exists() else 0
    position = 0 if size < position else position
    line = b""
    if size > position:
        with EVENTS.open("rb") as file:
            file.seek(position)
            line = file.readline()
    if not line.endswith(b"\\n"):
        time.sleep(0.1)
        continue
    sale = json.loads(line)
    big = "  BIG" if Decimal(sale["amount"]) > 1000 else ""
    print(f"sale {sale['sale_id']:>3} {sale['amount']:>8}  seen {time.time() - sale['at']:5.1f} s after it was sold{big}", flush=True)
    position += len(line)
    POSITION.write_text(str(position), encoding="ascii")
    left -= 1
'''

MANY = '''# Writes the same 5000 sales twice: as one file of rows, and as 5000 single commands.
from pathlib import Path

sales = [(number, f"{number % 900 + 10}.00") for number in range(1, 5001)]
Path("lake/many.csv").write_bytes(("sale_id,amount\\n" + "".join(f"{number},{amount}\\n" for number, amount in sales)).encode())
Path("lake/many.sql").write_bytes("".join(f"INSERT INTO raw.sales VALUES ({number}, {amount});\\n" for number, amount in sales).encode())
print("5000 sales in lake/many.csv, and the same 5000 in lake/many.sql")
'''

SHOW = '''# Reads a map, and prints each road from a source to a consumer.
#   python show_map.py map.csv
# A map has three columns: from, to, how. A place that nothing goes into is a source. A place that nothing leaves is a consumer.
import csv
import sys

with open(sys.argv[1], newline="", encoding="utf-8") as file:
    roads = [(row["from"].strip(), row["to"].strip(), row["how"].strip()) for row in csv.DictReader(file)]
starts, ends = {road[0] for road in roads}, {road[1] for road in roads}


def follow(place, text, seen):
    if place in seen:
        print(f"{text}   goes round in a circle")
    elif place not in starts:
        print(text)
    for start, end, how in roads:
        if start == place and place not in seen:
            follow(end, f"{text} ={how}=> {end}", seen | {place})


for source in sorted(starts - ends):
    follow(source, source, frozenset())
'''

BAD = "order_id,customer_id,ordered_on,amount,paid\n90,1,2026-12-21,75.00,true\n91,2,2026-12-21,free,true\n"

DESIGN = """request,question,answer,why
manager,pace,,
manager,order,,
manager,store,,
guard,pace,,
partner,pace,,
partner,order,,
customer,store,,
photos,store,,
"""

TASK = """# Shop flow: the task

Part one: one flow, from the source to a person
The accountant asks: how much money did the bank send each month, and how much of it do we not know?
Write four files in the folder bank. Each one is one step. Run them from shop-flow:
- psql -f bank/extract.sql: copies sales.payments to lake/payments.csv, and sales.orders to lake/orders.csv, with a header.
  All the rows, as they are. Take these columns: payment_id, order_id, paid_on, amount.
  And of the orders: order_id, customer_id, ordered_on, amount, paid. The same as in the video.
- psql -d warehouse -f bank/load.sql: puts the two files in raw.payments and raw.orders. A second run doubles nothing.
- psql -d warehouse -f bank/transform.sql: makes mart.money again: month, received, unknown. One row for each month of paid_on.
  month is written like 2026-12. received is all the money of that month.
  unknown is the part of it with an order_id that is not in raw.orders, or with no order_id. It is 0 when there is none.
- psql -d warehouse -f bank/serve.sql: shows month, received, unknown, by month.
- path.csv says what the road is: step,reads,writes,file. Four lines: extract, load, transform, serve.
  Write the names as they are in your files, with a space between two names. The last step writes accountant.
No money may get lost on the road: what left shop is what the accountant sees.

Part two: choose, and say why
Five requests came in. Read each one to the end before you choose.
- manager  : I read the sales by month every morning at 8. I compare three years. Each month I ask for something new.
- guard    : Tell me within 5 seconds when a sale is over 1000, while the customer is still at the till.
- partner  : Send us a file of the orders every night. The card numbers may never leave the shop.
- customer : Where is my order now? I look at one order, and I want it as it is this minute.
- photos   : Keep the photos of every delivery. Nobody has a question for them yet.
design.csv: fill in answer and why.
- pace  : batch, or streaming.
- order : ETL, or ELT.
- store : where the answer is read from: database, warehouse, or lake.
- why   : the words of the request that decide it. Copy them, at least two words. No comma is needed.
map.csv: from,to,how. Draw all five on one map. how is batch, streaming, or direct (someone reads it there, with no copy).
- Sources   : shop, till, camera.
- Stations  : lake, warehouse, clean (a program that takes the card numbers out).
- Consumers : manager, guard, partner, customer, archive (whoever opens the photos one day).
- python show_map.py map.csv prints the roads. The manager gets his numbers from shop, by way of the lake and the warehouse.
  The lake joins roads, so the list also shows some that nobody asked for. Look for the five that you need.
- Everything is committed in Git.
"""

IGNORE = "# The data and the results are made again by running the flow, so Git leaves them out.\nlake/*\nout/*\n"

project = {"warehouse.sql": WAREHOUSE, "etl.py": ETL, "till.py": TILL, "batch.py": BATCH, "stream.py": STREAM, "many.py": MANY,
           "show_map.py": SHOW, "bad.csv": BAD, "design.csv": DESIGN, "path.csv": "step,reads,writes,file\n", "map.csv": "from,to,how\n",
           ".gitignore": IGNORE, "TASK.md": TASK}

if (HERE / "shop-flow").exists():
    print("STOPPED: shop-flow is already here. Nothing was changed.")
    sys.exit(1)

for name in ("shop-flow", "shop-flow/lake", "shop-flow/out", "shop-flow/bank"):
    (HERE / name).mkdir()
for name, text in project.items():
    (HERE / "shop-flow" / name).write_text(text, encoding="ascii", newline="\n")

print("Made : shop-flow")
print("Data : made up")
