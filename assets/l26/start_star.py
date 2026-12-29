# Makes the folder of lecture twenty-six: a shop with two branches, the ready files of a star, and the task.
# It uses its own database, star. It never touches shop, warehouse or tanta. The connection is still the pg.env of lecture seventeen.
# All data is made up. There is no password in this file.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

SOURCE = r"""-- The shop, as its programs write it: third normal form, as in lecture twenty-five, and now with two branches.
-- You can run this file as often as you like: psql -d star -f source.sql
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP SCHEMA IF EXISTS sales, buying, returned CASCADE;
CREATE SCHEMA sales;
CREATE TABLE sales.departments (department_id integer PRIMARY KEY, name text NOT NULL);
CREATE TABLE sales.categories (category_id integer PRIMARY KEY, name text NOT NULL, department_id integer NOT NULL REFERENCES sales.departments);
CREATE TABLE sales.products (product_id integer PRIMARY KEY, code text NOT NULL UNIQUE, name text NOT NULL, unit text NOT NULL,
    category_id integer NOT NULL REFERENCES sales.categories);
CREATE TABLE sales.customers (customer_id integer PRIMARY KEY, name text NOT NULL, area text NOT NULL);
CREATE TABLE sales.branches (branch_id integer PRIMARY KEY, name text NOT NULL);
CREATE TABLE sales.orders (order_id integer PRIMARY KEY, customer_id integer REFERENCES sales.customers, branch_id integer NOT NULL REFERENCES sales.branches,
    ordered_on date NOT NULL, packed_on date, delivered_on date, delivery_fee numeric(10,2) NOT NULL);
CREATE TABLE sales.lines (order_id integer REFERENCES sales.orders, product_id integer REFERENCES sales.products,
    quantity integer NOT NULL, price numeric(10,2) NOT NULL, PRIMARY KEY (order_id, product_id));
CREATE TABLE sales.stock (counted_on date, branch_id integer REFERENCES sales.branches, product_id integer REFERENCES sales.products,
    on_hand integer NOT NULL, PRIMARY KEY (counted_on, branch_id, product_id));
INSERT INTO sales.departments VALUES (1, 'Food'), (2, 'Home');
INSERT INTO sales.categories VALUES (1, 'Grains', 1), (2, 'Oils', 1), (3, 'Drinks', 1), (4, 'Cleaning', 2);
INSERT INTO sales.products VALUES (1, 'RICE', 'Rice', 'kg', 1), (2, 'PASTA', 'Pasta', 'box', 1), (3, 'OIL', 'Oil', 'bottle', 2),
    (4, 'TEA', 'Tea', 'box', 3), (5, 'SOAP', 'Soap', 'bar', 4);
INSERT INTO sales.customers VALUES (1, 'Mona', 'East'), (2, 'Karim', 'West'), (3, 'Salma', 'East'), (4, 'Omar', 'Center');
INSERT INTO sales.branches VALUES (1, 'Tanta'), (2, 'Alex');
-- An order with no customer is a person who came in, paid and left. Nobody wrote a name.
INSERT INTO sales.orders VALUES
    (1, 1, 1, '2026-11-05', '2026-11-05', '2026-11-06', 20.00), (2, 2, 2, '2026-11-12', '2026-11-13', '2026-11-15', 25.00),
    (3, NULL, 1, '2026-11-20', '2026-11-20', '2026-11-20', 0.00), (4, 3, 2, '2026-11-28', '2026-11-29', '2026-12-01', 25.00),
    (5, 1, 1, '2026-12-01', '2026-12-01', '2026-12-02', 20.00), (6, 4, 1, '2026-12-03', '2026-12-04', '2026-12-04', 20.00),
    (7, 2, 2, '2026-12-08', '2026-12-08', '2026-12-10', 25.00), (8, NULL, 2, '2026-12-10', '2026-12-10', '2026-12-10', 0.00),
    (9, 3, 1, '2026-12-15', '2026-12-16', '2026-12-17', 20.00), (10, 4, 1, '2026-12-18', '2026-12-19', NULL, 20.00);
INSERT INTO sales.lines VALUES
    (1, 1, 5, 30.00), (1, 3, 2, 75.00), (1, 4, 1, 20.00), (2, 1, 10, 30.00), (3, 4, 2, 20.00), (3, 5, 3, 15.00), (4, 3, 1, 75.00),
    (4, 2, 4, 18.00), (5, 1, 4, 32.00), (5, 5, 2, 15.00), (6, 1, 3, 32.00), (6, 2, 2, 18.00), (6, 3, 1, 78.00), (7, 4, 3, 20.00),
    (7, 5, 1, 15.00), (8, 1, 2, 32.00), (9, 3, 2, 78.00), (9, 1, 6, 32.00), (10, 2, 5, 18.00);
INSERT INTO sales.stock VALUES
    ('2026-11-15', 1, 1, 34), ('2026-11-15', 1, 3, 8), ('2026-11-15', 2, 1, 20), ('2026-11-15', 2, 3, 6),
    ('2026-11-30', 1, 1, 30), ('2026-11-30', 1, 3, 7), ('2026-11-30', 2, 1, 18), ('2026-11-30', 2, 3, 5),
    ('2026-12-10', 1, 1, 42), ('2026-12-10', 1, 3, 6), ('2026-12-10', 2, 1, 15), ('2026-12-10', 2, 3, 14),
    ('2026-12-20', 1, 1, 35), ('2026-12-20', 1, 3, 4), ('2026-12-20', 2, 1, 13), ('2026-12-20', 2, 3, 12);
-- The people who buy have their own program, and their own words. kind is what they call a category.
CREATE SCHEMA buying;
CREATE TABLE buying.items (code text PRIMARY KEY, kind text NOT NULL);
CREATE TABLE buying.buys (buy_id integer PRIMARY KEY, branch_id integer NOT NULL, bought_on date NOT NULL);
CREATE TABLE buying.lines (buy_id integer REFERENCES buying.buys, code text REFERENCES buying.items, quantity integer NOT NULL,
    cost numeric(10,2) NOT NULL, PRIMARY KEY (buy_id, code));
INSERT INTO buying.items VALUES ('RICE', 'Dry goods'), ('PASTA', 'Dry goods'), ('OIL', 'Dry goods'), ('TEA', 'Dry goods'), ('SOAP', 'Home goods');
INSERT INTO buying.buys VALUES (1, 1, '2026-11-03'), (2, 2, '2026-11-10'), (3, 1, '2026-12-02'), (4, 2, '2026-12-09');
INSERT INTO buying.lines VALUES (1, 'RICE', 40, 22.00), (1, 'OIL', 10, 60.00), (2, 'RICE', 30, 22.00), (3, 'RICE', 20, 24.00),
    (3, 'TEA', 30, 14.00), (3, 'SOAP', 20, 10.00), (4, 'PASTA', 25, 13.00), (4, 'OIL', 10, 61.00);
-- What came back. One slip is one visit to the customer: it has one reason and one fee, and it can hold many products.
CREATE SCHEMA returned;
CREATE TABLE returned.reasons (reason_id integer PRIMARY KEY, reason text NOT NULL);
CREATE TABLE returned.slips (slip_id integer PRIMARY KEY, order_id integer NOT NULL REFERENCES sales.orders, returned_on date NOT NULL,
    reason_id integer REFERENCES returned.reasons, pickup_fee numeric(10,2) NOT NULL);
CREATE TABLE returned.lines (slip_id integer REFERENCES returned.slips, product_id integer REFERENCES sales.products, quantity integer NOT NULL,
    amount numeric(10,2) NOT NULL, PRIMARY KEY (slip_id, product_id));
INSERT INTO returned.reasons VALUES (1, 'Damaged'), (2, 'Wrong item'), (3, 'Changed mind');
INSERT INTO returned.slips VALUES (1, 1, '2026-11-09', 1, 15.00), (2, 4, '2026-12-02', 2, 20.00), (3, 6, '2026-12-07', NULL, 15.00),
    (4, 8, '2026-12-12', 1, 0.00), (5, 9, '2026-12-20', 3, 15.00);
INSERT INTO returned.lines VALUES (1, 3, 1, 75.00), (1, 4, 1, 20.00), (2, 2, 2, 36.00), (3, 1, 1, 32.00), (3, 2, 1, 18.00), (3, 3, 1, 78.00),
    (4, 1, 1, 32.00), (5, 3, 1, 78.00);
COMMIT;
\echo the shop has 10 orders
"""

DIMS = r"""-- Empties mart, and makes three dimensions: day, customer and branch. dim_product is made on screen, in product.sql.
-- You can run this file as often as you like. The facts go too, so run their files again after it.
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP SCHEMA IF EXISTS mart CASCADE;
CREATE SCHEMA mart;
-- One row is one day, also the days on which nothing happened.
CREATE TABLE mart.dim_day (day date PRIMARY KEY, month text NOT NULL, weekday text NOT NULL);
INSERT INTO mart.dim_day (day, month, weekday)
SELECT day, to_char(day, 'YYYY-MM'), trim(to_char(day, 'Day')) FROM generate_series('2026-10-01'::date, '2027-03-31', '1 day') AS day;
-- One row is one customer. Number 0 is for the orders that have none.
CREATE TABLE mart.dim_customer (customer_key integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY, customer_id integer NOT NULL UNIQUE,
    customer text NOT NULL, area text NOT NULL);
INSERT INTO mart.dim_customer (customer_id, customer, area) VALUES (0, 'Walk-in', 'Unknown');
INSERT INTO mart.dim_customer (customer_id, customer, area) SELECT customer_id, name, area FROM sales.customers ORDER BY customer_id;
-- One row is one branch.
CREATE TABLE mart.dim_branch (branch_key integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY, branch_id integer NOT NULL UNIQUE, branch text NOT NULL);
INSERT INTO mart.dim_branch (branch_id, branch) SELECT branch_id, name FROM sales.branches ORDER BY branch_id;
COMMIT;
\echo mart has 3 dimensions
"""

LONG = """-- Sales by month and by department, straight from the tables of the shop.
SELECT to_char(o.ordered_on, 'YYYY-MM') AS month, d.name AS department, sum(l.quantity * l.price) AS sales
FROM sales.lines AS l
JOIN sales.orders AS o ON o.order_id = l.order_id
JOIN sales.products AS p ON p.product_id = l.product_id
JOIN sales.categories AS c ON c.category_id = p.category_id
JOIN sales.departments AS d ON d.department_id = c.department_id
GROUP BY to_char(o.ordered_on, 'YYYY-MM'), d.name
ORDER BY month, department;
"""

WEEK = """SELECT b.branch, d.weekday, sum(f.amount) AS sales
FROM mart.fact_sales AS f
JOIN mart.dim_day AS d ON d.day = f.day
JOIN mart.dim_branch AS b ON b.branch_key = f.branch_key
GROUP BY b.branch, d.weekday
ORDER BY sales DESC;
"""

FEES = """-- The delivery fees, and the lines beside them. The total looks fine, and it is not.
SELECT sum(o.delivery_fee) AS fees
FROM sales.orders AS o
JOIN sales.lines AS l ON l.order_id = o.order_id;
"""

SNOW = r"""-- The same facts, with the product dimension cut in three: product, category, department. You can run this file as often as you like.
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP SCHEMA IF EXISTS snow CASCADE;
CREATE SCHEMA snow;
CREATE TABLE snow.dim_department (department_key integer PRIMARY KEY, department text NOT NULL);
CREATE TABLE snow.dim_category (category_key integer PRIMARY KEY, category text NOT NULL, department_key integer NOT NULL REFERENCES snow.dim_department);
CREATE TABLE snow.dim_product (product_key integer PRIMARY KEY, product text NOT NULL, unit text NOT NULL, category_key integer NOT NULL REFERENCES snow.dim_category);
INSERT INTO snow.dim_department SELECT department_id, name FROM sales.departments;
INSERT INTO snow.dim_category SELECT category_id, name, department_id FROM sales.categories;
INSERT INTO snow.dim_product SELECT d.product_key, d.product, d.unit, p.category_id FROM mart.dim_product AS d JOIN sales.products AS p ON p.product_id = d.product_id;
CREATE TABLE snow.fact_sales (LIKE mart.fact_sales);
INSERT INTO snow.fact_sales SELECT * FROM mart.fact_sales;
ALTER TABLE snow.fact_sales ADD PRIMARY KEY (order_id, product_key), ADD FOREIGN KEY (product_key) REFERENCES snow.dim_product,
    ADD FOREIGN KEY (day) REFERENCES mart.dim_day, ADD FOREIGN KEY (customer_key) REFERENCES mart.dim_customer, ADD FOREIGN KEY (branch_key) REFERENCES mart.dim_branch;
COMMIT;
\echo snow is ready
"""

BY_STAR = """SELECT p.department, sum(f.amount) AS sales
FROM mart.fact_sales AS f
JOIN mart.dim_product AS p ON p.product_key = f.product_key
GROUP BY p.department
ORDER BY p.department;
"""

BY_SNOW = """SELECT d.department, sum(f.amount) AS sales
FROM snow.fact_sales AS f
JOIN snow.dim_product AS p ON p.product_key = f.product_key
JOIN snow.dim_category AS c ON c.category_key = p.category_key
JOIN snow.dim_department AS d ON d.department_key = c.department_key
GROUP BY d.department
ORDER BY d.department;
"""

WORDS = """-- Sold and bought by category, each side with its own words.
WITH sold AS (
    SELECT c.name AS category, sum(l.quantity * l.price) AS sold
    FROM sales.lines AS l
    JOIN sales.products AS p ON p.product_id = l.product_id
    JOIN sales.categories AS c ON c.category_id = p.category_id
    GROUP BY c.name
), bought AS (
    SELECT i.kind AS category, sum(l.quantity * l.cost) AS bought
    FROM buying.lines AS l
    JOIN buying.items AS i ON i.code = l.code
    GROUP BY i.kind
)
SELECT sold.category AS sales_says, bought.category AS buying_says, sold, bought
FROM sold
FULL JOIN bought ON bought.category = sold.category
ORDER BY sales_says, buying_says;
"""

BUYS = r"""-- The purchases on the same dimensions as the sales. One row is one product in one purchase. You can run this file as often as you like.
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP TABLE IF EXISTS mart.fact_buys;
CREATE TABLE mart.fact_buys (
    buy_id integer NOT NULL,
    product_key integer NOT NULL REFERENCES mart.dim_product,
    day date NOT NULL REFERENCES mart.dim_day,
    branch_key integer NOT NULL REFERENCES mart.dim_branch,
    quantity integer NOT NULL,
    amount numeric(10,2) NOT NULL,
    PRIMARY KEY (buy_id, product_key)
);
INSERT INTO mart.fact_buys (buy_id, product_key, day, branch_key, quantity, amount)
SELECT l.buy_id, p.product_key, b.bought_on, r.branch_key, l.quantity, l.quantity * l.cost
FROM buying.lines AS l
JOIN buying.buys AS b ON b.buy_id = l.buy_id
JOIN sales.products AS s ON s.code = l.code
JOIN mart.dim_product AS p ON p.product_id = s.product_id
JOIN mart.dim_branch AS r ON r.branch_id = b.branch_id;
COMMIT;
\echo fact_buys is on the same dimensions
"""

MATRIX = """-- Which fact stands on which dimension. It reads the foreign keys of mart, so it is never old.
SELECT f.relname AS fact,
    max(CASE WHEN d.relname = 'dim_day' THEN 'x' ELSE '' END) AS day,
    max(CASE WHEN d.relname = 'dim_product' THEN 'x' ELSE '' END) AS product,
    max(CASE WHEN d.relname = 'dim_branch' THEN 'x' ELSE '' END) AS branch,
    max(CASE WHEN d.relname = 'dim_customer' THEN 'x' ELSE '' END) AS customer
FROM pg_constraint AS k
JOIN pg_class AS f ON f.oid = k.conrelid
JOIN pg_class AS d ON d.oid = k.confrelid
JOIN pg_namespace AS n ON n.oid = f.relnamespace
WHERE k.contype = 'f' AND n.nspname = 'mart' AND f.relname LIKE 'fact%'
GROUP BY f.relname
ORDER BY f.relname;
"""

DRAW = r'''# Reads one fact table and its dimensions from the database, and draws them in star.html. Nothing leaves this machine.
#   python draw_star.py mart.fact_sales
# The lines are the foreign keys that are really there, so the picture is never old.
import subprocess
import sys

INK, RUST, PAPER, GREY = "#15171C", "#B93D0E", "#F5F2EA", "#6B6E76"
ROW, HEAD, WIDE, GAP = 26, 40, 270, 150
KEYS = """SELECT k.conrelid::regclass, a.attname, k.confrelid::regclass FROM pg_constraint AS k
    JOIN pg_attribute AS a ON a.attrelid = k.conrelid AND a.attnum = k.conkey[1] WHERE k.contype = 'f' ORDER BY a.attnum"""
FACTS = "SELECT a.attrelid::regclass, a.attname FROM pg_attribute AS a JOIN pg_class AS c ON c.oid = a.attrelid WHERE c.relkind = 'r' AND a.attnum > 0 AND NOT a.attisdropped ORDER BY a.attnum"


def ask(question):
    done = subprocess.run(["psql", "-X", "-w", "-d", "star", "-At", "-F", ",", "-c", question], capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr.strip().splitlines() or ["psql did not answer"])[0]))
        sys.exit(1)
    return [line.split(",") for line in done.stdout.splitlines()]


def tall(name):
    return HEAD + ROW * len(columns[name]) + 10


fact = sys.argv[1] if len(sys.argv) == 2 else "mart.fact_sales"
columns, arms = {}, {}
for name, column in ask(FACTS):
    columns.setdefault(name, []).append(column)
for name, column, other in ask(KEYS):
    arms.setdefault(name, {}).setdefault(other, column)
if fact not in columns:
    print(f"STOPPED: there is no table {ascii(fact)}")
    sys.exit(1)

# Every dimension of the fact is an arm, and what hangs on it stands further out. The longest arms go to the right.
rows = []
for name in arms.get(fact, {}):
    arm = [name]
    while arms.get(arm[-1]):
        arm.append(next(iter(arms[arm[-1]])))
    rows.append(arm)
rows.sort(key=len, reverse=True)
sides = (rows[1::2], rows[0::2])
left, right = (max((len(arm) for arm in side), default=0) for side in sides)
high = max([tall(fact) + 80] + [sum(max(map(tall, arm)) + 70 for arm in side) for side in sides])
x0 = 40 + left * (WIDE + GAP)
spot = {fact: (x0, (high - tall(fact)) / 2)}
lines = []
for side, step in zip(sides, (-1, 1)):
    free = (high - sum(max(map(tall, arm)) for arm in side)) / (len(side) + 1)
    y = free
    for arm in side:
        for far, name in enumerate(arm, 1):
            spot[name] = (x0 + step * far * (WIDE + GAP), y)
            lines.append((fact if far == 1 else arm[far - 2], name, step))
        y += max(map(tall, arm)) + free
out = [f'<g stroke="{INK}" stroke-width="3">']
for one, other, step in lines:
    (ax, ay), (bx, by) = spot[one], spot[other]
    ya = ay + HEAD + ROW * columns[one].index(arms[one][other]) + 14
    out.append(f'<line x1="{ax + (WIDE if step == 1 else 0)}" y1="{ya:.0f}" x2="{bx + (0 if step == 1 else WIDE)}" y2="{by + HEAD + 14:.0f}"/>')
out.append("</g>")
for name, (x, y) in spot.items():
    paint = RUST if name == fact else INK
    out.append(f'<rect x="{x}" y="{y:.0f}" width="{WIDE}" height="{tall(name)}" fill="white" stroke="{paint}" stroke-width="2.5"/>'
               f'<rect x="{x}" y="{y:.0f}" width="{WIDE}" height="{HEAD - 6}" fill="{paint}"/>'
               f'<text x="{x + 14}" y="{y + 24:.0f}" font-size="20" font-weight="bold" fill="{PAPER}">{name.partition(".")[2]}</text>')
    for number, column in enumerate(columns[name]):
        shade = GREY if column in arms.get(name, {}).values() else INK
        out.append(f'<text x="{x + 14}" y="{y + HEAD + ROW * number + 19:.0f}" font-size="17" fill="{shade}">{column}</text>')
picture = "\n".join(out)
with open("star.html", "w", encoding="utf-8") as file:
    file.write(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Star</title>
<style>body {{ margin: 0; background: {PAPER}; }} svg {{ display: block; width: 100vw; height: 100vh; font-family: Consolas, monospace; }}</style></head>
<body><svg viewBox="0 0 {80 + WIDE + (left + right) * (WIDE + GAP)} {high:.0f}">
{picture}
</svg></body></html>
""")
print(f"{fact} and {len(spot) - 1} dimensions are in star.html")
'''

TASK = """# Shop star: the task

Part one: the returns, and the grain before the tables
The owner asks two things:
- How much money went back, by month, by category and by reason?
- How much did we pay for the visits that fetched the returns, by month and by branch?
The source is the schema returned. Read it first: one slip is one visit, and it can hold many products.
1. Add two lines to grain.csv: fact,one_row_is,key,measures. Their names are fact_returns and fact_pickups.
   one_row_is is a short sentence that says what one row is. key is the primary key. measures are the numbers.
   Put a space between two names. No commas inside a column.
2. Commit grain.csv. Only then write the tables: the checker looks at the order in Git.
3. Write returns.sql. Run it with psql -d star -f returns.sql. A second run doubles nothing.
   - mart.dim_reason: reason_key, reason_id, reason. A number of ours, as in dims.sql.
     A slip with no reason goes to the row with reason_id 0. Its reason is: Not written.
   - The two facts take these columns, and each one takes only what fits its grain:
     slip_id, product_key, day, customer_key, branch_key, reason_key, quantity, amount, pickup_fee.
   - The day is the day of the return. The customer and the branch are those of the order.
   - Every key, and the day, points to its dimension with a foreign key.
   - It uses the dimensions that are in mart already. It does not change them.
4. No row and no pound of the slips gets lost, and none is counted twice.

Part two: which numbers add up, and two facts side by side
- measures.csv: write additive, semi-additive or non-additive in kind.
- closing.sql: month, product, on_hand. How much was in the shop at the end of each month, all branches together?
  Each branch counts on its own days. Take the last count of the month for each branch and product.
- compare.sql: month, category, sold, bought. The money of fact_sales beside the money of fact_buys.
  One row for each month and category that has a sale or a purchase. Write 0 for the side that has nothing.
- Both files are one SELECT on the tables of mart, in the order of the first two columns.
  Run them with psql -d star -f closing.sql and psql -d star -f compare.sql.
- Everything is committed in Git.
"""

MEASURES = """measure,kind
amount of a sale,
delivery fee of an order,
stock on hand,
price of one unit,
profit in percent,
money in the drawer at closing time,
different customers of a day,
cost of a purchase,
"""

IGNORE = "# The picture and the results are made again, so Git leaves them out.\nstar.html\nout/\n"

project = {"source.sql": SOURCE, "dims.sql": DIMS, "long.sql": LONG, "fees.sql": FEES, "week.sql": WEEK, "snow.sql": SNOW, "by_star.sql": BY_STAR,
           "by_snow.sql": BY_SNOW, "words.sql": WORDS, "buys.sql": BUYS, "matrix.sql": MATRIX, "draw_star.py": DRAW,
           "grain.csv": "fact,one_row_is,key,measures\n", "measures.csv": MEASURES, ".gitignore": IGNORE, "TASK.md": TASK}

if (HERE / "shop-star").exists():
    print("STOPPED: shop-star is already here. Nothing was changed.")
    sys.exit(1)

for name in ("shop-star", "shop-star/out"):
    (HERE / name).mkdir()
for name, text in project.items():
    (HERE / "shop-star" / name).write_text(text, encoding="ascii", newline="\n")

print("Made : shop-star")
print("Data : made up")
