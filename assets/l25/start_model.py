# Makes the folder of lecture twenty-five: the sheet of a branch, a program that draws an ERD, and the task.
# It uses its own database, tanta. It never touches shop or warehouse. The connection is still the pg.env of lecture seventeen.
# All data is made up. There is no password in this file.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

SHEET = """order_id,ordered_on,card,customer,phone,item_1,unit_1,qty_1,price_1,item_2,unit_2,qty_2,price_2
1,2026-12-01,C01,Mona,010-0001,Rice,kg,5,30.00,Oil,bottle,2,75.00
2,2026-12-03,C02,Karim,010-0002,Tea,box,3,20.00,,,,
3,2026-12-05,C03,Karim,010-0003,Rice,kg,10,30.00,Tea,box,1,20.00
4,2026-12-08,C04,Salma,010-0004,Oil,bottle,1,75.00,,,,
5,2026-12-12,C01,Mona,010-0009,Rice,kg,4,32.00,Oil,bottle,1,75.00
6,2026-12-15,C02,Karim,010-0002,Rice,kg,2,32.00,Oil,bottle,1,78.00
"""

BUYING = """buy_id,bought_on,code,supplier,phone,item_1,unit_1,qty_1,cost_1,item_2,unit_2,qty_2,cost_2
1,2026-11-25,S1,Nile Foods,010-0101,Rice,kg,100,22.00,Oil,bottle,40,60.00
2,2026-12-02,S2,Delta Trade,010-0102,Tea,box,50,14.00,,,,
3,2026-12-09,S1,Nile Foods,010-0108,Rice,kg,80,24.00,,,,
4,2026-12-14,S3,Nile Foods,010-0103,Oil,bottle,30,58.00,Sugar,kg,60,18.00
5,2026-12-19,S2,Delta Trade,010-0102,Tea,box,40,15.00,Oil,bottle,20,61.00
"""

LOAD = r"""-- Puts {file}.csv in one table, old.{file}, just as it is. You can run this file as often as you like.
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
CREATE SCHEMA IF NOT EXISTS old;
DROP TABLE IF EXISTS old.{file};
CREATE TABLE old.{file} ({columns},
    item_1 text, unit_1 text, qty_1 integer, {money}_1 numeric(10,2), item_2 text, unit_2 text, qty_2 integer, {money}_2 numeric(10,2));
\copy old.{file} FROM '{file}.csv' CSV HEADER
COMMIT;
\echo {file}.csv is in old.{file}
"""

BY_PHONE = r"""-- A try: the phone is the key of the customer. You can run this file as often as you like.
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP SCHEMA IF EXISTS try CASCADE;
CREATE SCHEMA try;
CREATE TABLE try.customers (phone text PRIMARY KEY, name text NOT NULL);
CREATE TABLE try.orders (order_id integer PRIMARY KEY, phone text NOT NULL REFERENCES try.customers);
INSERT INTO try.customers (phone, name) VALUES ('010-0001', 'Mona'), ('010-0002', 'Karim');
INSERT INTO try.orders (order_id, phone) VALUES (1, '010-0001'), (2, '010-0002'), (5, '010-0001');
COMMIT;
\echo the phone is the key
"""

FEW = r"""-- A few rows for the tables of tables.sql. Run it once, straight after tables.sql.
\set QUIET on
\set ON_ERROR_STOP on
BEGIN;
INSERT INTO sales.customers (card, name, phone) VALUES ('C01', 'Mona', '010-0009'), ('C02', 'Karim', '010-0002');
INSERT INTO sales.products (name, unit) VALUES ('Rice', 'kg'), ('Oil', 'bottle');
INSERT INTO sales.orders (order_id, customer_id, ordered_on) VALUES (1, 1, '2026-12-01');
INSERT INTO sales.lines (order_id, product_id, quantity, price) VALUES (1, 1, 5, 30.00), (1, 2, 2, 75.00);
COMMIT;
\echo order 1 has 2 lines
"""

MOVE = r"""-- Moves the four tables of third normal form into the tables of tables.sql. You can run this file as often as you like.
-- The customers and the products get a number of ours. The JOIN finds the number again by the card and by the name.
\set QUIET on
\set ON_ERROR_STOP on
BEGIN;
TRUNCATE sales.customers, sales.orders, sales.products, sales.lines RESTART IDENTITY;
INSERT INTO sales.customers (card, name, phone) SELECT card, customer, phone FROM old.customers ORDER BY card;
INSERT INTO sales.products (name, unit) SELECT product, unit FROM old.products ORDER BY product;
INSERT INTO sales.orders (order_id, customer_id, ordered_on)
SELECT o.order_id, c.customer_id, o.ordered_on
FROM old.orders AS o
JOIN sales.customers AS c ON c.card = o.card;
INSERT INTO sales.lines (order_id, product_id, quantity, price)
SELECT l.order_id, p.product_id, l.quantity, l.price
FROM old.lines AS l
JOIN sales.products AS p ON p.name = l.product;
COMMIT;
\echo the sheet is in sales now
"""

ROWS = """SELECT o.order_id, o.ordered_on, c.card, c.name AS customer, c.phone, p.name AS product, p.unit, l.quantity, l.price
FROM sales.orders AS o
JOIN sales.customers AS c ON c.customer_id = o.customer_id
JOIN sales.lines AS l ON l.order_id = o.order_id
JOIN sales.products AS p ON p.product_id = l.product_id"""

AGAIN = "-- The sheet again, made from the four tables.\n" + ROWS + "\nORDER BY o.order_id, p.name;\n"
LOST = """-- The rows that were in the sheet, and that the four tables do not give back.
SELECT order_id, ordered_on, card, customer, phone, product, unit, quantity, price
FROM old.first
EXCEPT
""" + ROWS + "\nORDER BY order_id, product;\n"

ERD = """# The branch of Tanta

```mermaid
erDiagram
    customers {
        int customer_id PK
        text card UK
        text name
        text phone
    }
    orders {
        int order_id PK
        int customer_id FK
        date ordered_on
    }
    products {
        int product_id PK
        text name UK
        text unit
    }
```
"""

DRAW = r'''# Reads the ERD in erd.md, and draws it in erd.html. Nothing leaves this machine.
#   python draw_erd.py
# erd.md is written in Mermaid, so GitHub draws the same file too. This program knows the small part that the lecture uses.
import re
import sys
from pathlib import Path

LINK = re.compile(r"(\w+)\s+(\|\||\|o|\}o|\}\|)(?:--|\.\.)(\|\||o\||o\{|\|\{)\s+(\w+)\s*:\s*(.+)")
FACT = re.compile(r'(\w+)\s+(\w+)\s*((?:(?:PK|FK|UK)(?:\s*,\s*)?)*)\s*(?:"[^"]*")?')
INK, RUST, PAPER, LINE = "#15171C", "#B93D0E", "#F5F2EA", "#D5CFC0"
ROW, HEAD, GAP, SPACE = 30, 44, 270, 46


def stop(number, text):
    print(f"STOPPED: line {number} of erd.md: {text}")
    sys.exit(1)


def read():
    tables, links, inside, name = {}, [], False, None
    for number, line in enumerate(Path("erd.md").read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if line.startswith("```"):
            inside = line == "```mermaid"
        elif not inside or not line or line == "erDiagram" or line.startswith("%%"):
            continue
        elif name:
            fact = FACT.fullmatch(line)
            if line == "}":
                name = None
            elif fact:
                tables[name].append((fact[2], fact[1], re.findall("PK|FK|UK", fact[3])))
            else:
                stop(number, "expected a type, a name, and then PK or FK")
        elif re.fullmatch(r"\w+\s*\{", line):
            name = line.rstrip("{ ")
            tables.setdefault(name, [])
        elif LINK.fullmatch(line):
            one, left, right, other, label = LINK.fullmatch(line).groups()
            links.append((one, left, right, other, label.strip('" ')))
        else:
            stop(number, "this is not a table and not a link")
    if name:
        stop(number, f"the table {name} has no closing brace")
    for one, _, _, other, _ in links:
        tables.setdefault(one, [])
        tables.setdefault(other, [])
    return tables, links


def many(sign):
    return "{" in sign or "}" in sign


def columns(tables, roads):
    """The parents stand on the left, and the children on the right."""
    level = dict.fromkeys(tables, 0)
    for _ in tables:
        for parent, child, *_ in roads:
            level[child] = min(max(level[child], level[parent] + 1), len(tables))
    last = max(level.values(), default=0)
    parents = {road[0] for road in roads}
    level = {name: level[name] if name in parents else last for name in tables} if roads else level
    for _ in tables:
        for name in parents:
            level[name] = max(0, min(level[road[1]] for road in roads if road[0] == name) - 1)
    used = sorted(set(level.values()))
    places = [[name for name in tables if level[name] == one] for one in used]
    for _ in range(6):
        for column in places:
            spot = {name: at / max(1, len(col) - 1) if len(col) > 1 else 0.5 for col in places for at, name in enumerate(col)}
            near = {name: [spot[b if a == name else a] for a, b, *_ in roads if name in (a, b)] for name in column}
            column.sort(key=lambda name: sum(near[name]) / len(near[name]) if near[name] else 0.5)
    return places


def foot(x, y, side, sign):
    """The sign at the end of a line. side is 1 when the table is on the left of the line, and -1 when it is on the right."""
    draw = f'<path d="M{x + side * 26} {y - 9}V{y + 9}"/>' if "o" not in sign else f'<circle cx="{x + side * 29}" cy="{y}" r="7" fill="{PAPER}"/>'
    if many(sign):
        return draw + f'<path d="M{x + side * 20} {y}L{x} {y - 10}M{x + side * 20} {y}L{x} {y + 10}"/>'
    return draw + f'<path d="M{x + side * 14} {y - 9}V{y + 9}"/>'


def draw(tables, links):
    roads = [(b, a, right, left, label) if many(left) and not many(right) else (a, b, left, right, label) for a, left, right, b, label in links]
    size = {name: (max([len(name) * 13 + 40] + [len(f"{fact} {kind}") * 10.5 + 110 for fact, kind, _ in facts]), HEAD + ROW * max(1, len(facts)) + 10) for name, facts in tables.items()}
    places, spot, x = columns(tables, roads), {}, 50
    high = max(sum(size[name][1] + SPACE for name in column) - SPACE for column in places)
    for column in places:
        wide = max(size[name][0] for name in column)
        free = (high - sum(size[name][1] for name in column)) / (len(column) + 1)
        y = 50 + free
        for name in column:
            spot[name] = (x, y, wide, size[name][1])
            y += size[name][1] + free
        x += wide + GAP
    out = [f'<g fill="none" stroke="{INK}" stroke-width="2.4">']
    words = []
    leave, come = ({name: sorted((road for road in roads if road[end] == name), key=lambda road: spot[road[1 - end]][1]) for name in tables} for end in (0, 1))
    ends = {}
    for road in roads:
        (_, ay, _, ah), (_, by, _, bh) = spot[road[0]], spot[road[1]]
        ends[road] = (ay + ah * (leave[road[0]].index(road) + 1) / (len(leave[road[0]]) + 1), by + bh * (come[road[1]].index(road) + 1) / (len(come[road[1]]) + 1))
    # A line that goes down turns later than the ones under it, and a line that goes up turns before them. So they do not cross.
    order = sorted(roads, key=lambda road: (ends[road][0] > ends[road][1], ends[road][0] * (1 if ends[road][0] <= ends[road][1] else -1)))
    for road in order:
        parent, child, first, second, label = road
        (ax, _, aw, _), bx, (y1, y2) = spot[parent], spot[child][0], ends[road]
        turn = bx - 50 - 20 * [one for one in order if spot[one[1]][0] == bx].index(road)
        out.append(f'<path d="M{ax + aw} {y1:.0f}H{turn}V{y2:.0f}H{bx}"/>' + foot(ax + aw, round(y1), 1, first) + foot(bx, round(y2), -1, second))
        words.append(f'<text x="{ax + aw + 44}" y="{y1 - 9:.0f}" font-size="17" fill="#4A4D55" stroke="{PAPER}" stroke-width="6" paint-order="stroke">{label}</text>')
    out.append("</g>")
    for name, (x0, y0, wide, tall) in spot.items():
        out.append(f'<rect x="{x0}" y="{y0:.0f}" width="{wide}" height="{tall}" fill="white" stroke="{INK}" stroke-width="2"/>'
                   f'<rect x="{x0}" y="{y0:.0f}" width="{wide}" height="{HEAD - 6}" fill="{INK}"/>'
                   f'<text x="{x0 + 14}" y="{y0 + 27:.0f}" font-size="21" font-weight="bold" fill="{PAPER}">{name}</text>')
        for number, (fact, kind, keys) in enumerate(tables[name]):
            y = y0 + HEAD + ROW * number + 20
            out.append(f'<text x="{x0 + 14}" y="{y:.0f}" font-size="16" font-weight="bold" fill="{RUST}">{" ".join(keys)}</text>'
                       f'<text x="{x0 + 76}" y="{y:.0f}" font-size="18" fill="{INK}">{fact} <tspan fill="#6B6E76" font-size="15">{kind}</tspan></text>')
    return x - GAP + 50, high + 100, "\n".join(out + words)


tables, links = read()
if not tables:
    stop(1, "there is no table in it")
wide, tall, picture = draw(tables, links)
Path("erd.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>ERD</title>
<style>body {{ margin: 0; background: {PAPER}; }} svg {{ display: block; width: 100vw; height: 100vh; font-family: Consolas, monospace; }}</style></head>
<body><svg viewBox="0 0 {wide:.0f} {tall:.0f}">
{picture}
</svg></body></html>
""", encoding="utf-8")
print(f"{len(tables)} tables and {len(links)} links are in erd.html")
'''

TASK = """# Shop model: the task

Part one: the ERD of a shop that sells, delivers and buys
Finish erd.md. The four tables of the video stay: customers, orders, products, lines.
Add four more, with these names: drivers, payments, suppliers, supplies. supplies is the table in the middle.
These sentences come from the owner. Every one of them decides a line, a sign or a place.
1. A customer has many orders. A new customer has none yet. An order belongs to one customer.
2. An order has at least one line. A product is in many lines, or in none yet.
3. An order may be paid in parts, or not yet. Each payment is for one order.
4. A driver takes many orders. A new driver has none yet.
5. An order has no driver until it leaves the shop, and never more than one.
6. A supplier sells us many products. We write a supplier down only when he sells us at least one.
7. A product can come from many suppliers, or from none yet. Each supplier has his own cost for it.
Put each of these new facts in one table: paid_on, amount, cost, and a name and a phone for a driver and for a supplier.
- The keys of the new tables are driver_id, payment_id and supplier_id. supplies has no number of its own.
- Mark every key: PK, FK, or PK, FK for both. UK is up to you.
- The owner also wants to see the total of each order. Think about where it comes from before you write it.
- No other names. python draw_erd.py draws what you wrote, and start erd.html opens it.

Part two: the sheet of the purchases
buying.csv is one sheet: what the branch bought, from whom, and at what cost.
psql -d tanta -f buying.sql puts it in the table old.buying. Then write two files in the folder buying:
- psql -d tanta -f buying/tables.sql: makes the schema buying again, with four empty tables: suppliers, items, buys, buy_lines.
  The facts are: buy_id, bought_on, code, supplier, phone, item, unit, quantity, cost. No other names.
  Third normal form: a key may be in more than one table. Every other fact is in one table only.
  code and item never change, so they can be the keys. Every purchase has a supplier.
  The same item is never twice in one purchase. Nobody can delete a supplier or an item that a purchase still needs.
- psql -d tanta -f buying/fill.sql: moves everything from old.buying to the four tables. A second run doubles nothing.
  When a supplier has two phones or two names, the one with the newest bought_on is right.
- Every row and every pound of the sheet is in the four tables.
- Everything is committed in Git.
"""

IGNORE = "# The picture is made again by draw_erd.py, so Git leaves it out.\nerd.html\n"

keys = {"sheet": "order_id integer, ordered_on date, card text, customer text, phone text",
        "buying": "buy_id integer, bought_on date, code text, supplier text, phone text"}
project = {"sheet.csv": SHEET, "sheet.sql": LOAD.format(file="sheet", columns=keys["sheet"], money="price"),
           "buying.csv": BUYING, "buying.sql": LOAD.format(file="buying", columns=keys["buying"], money="cost"),
           "by_phone.sql": BY_PHONE, "few.sql": FEW, "move.sql": MOVE, "again.sql": AGAIN, "lost.sql": LOST,
           "erd.md": ERD, "draw_erd.py": DRAW, ".gitignore": IGNORE, "TASK.md": TASK}

if (HERE / "shop-model").exists():
    print("STOPPED: shop-model is already here. Nothing was changed.")
    sys.exit(1)

for name in ("shop-model", "shop-model/buying"):
    (HERE / name).mkdir()
for name, text in project.items():
    (HERE / "shop-model" / name).write_text(text, encoding="ascii", newline="\n")

print("Made : shop-model")
print("Data : made up")
