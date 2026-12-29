# Makes the folder of lecture twenty-three: a big shop, a way back, five slow queries, and the task.
# The tables are the ones that lectures seventeen to twenty-two left in the database shop. Here they get many more rows.
# All data is made up. There is no password here: the connection is still pg.env of lecture seventeen.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

BIG = r"""-- Fills shop with half a million orders. You can run this file as often as you like. It may take a minute.
-- The rows are made by a rule, not by chance, so they are the same on every machine.
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP TABLE IF EXISTS sales.daily, sales.months;
TRUNCATE sales.orders, sales.customers;
\ir ../../18/shop-queries/fill.sql
\ir ../../19/shop-joins/payments.sql
\ir ../../20/shop-totals/lines.sql
\ir ../../21/shop-rows/feed.sql
INSERT INTO sales.customers (customer_id, name, card, joined_on)
SELECT n, 'Customer ' || n, 'N' || n, DATE '2024-01-01' + n % 700
FROM generate_series(9, 20000) AS n;
INSERT INTO sales.orders (order_id, customer_id, ordered_on, amount, paid)
SELECT n, 9 + (n * 7919::bigint) % 19992, DATE '2024-01-01' + n / 460, 20 + (n * 104729::bigint) % 98000 / 100.0, n % 40 <> 0
FROM generate_series(1001, 500988) AS n;
INSERT INTO sales.lines (line_id, order_id, product, region, amount)
SELECT 2 * o.order_id + part, o.order_id, (ARRAY['Rice', 'Oil', 'Tea'])[1 + (o.order_id + part) % 3],
    (ARRAY['Cairo', 'Alex', 'Tanta'])[1 + o.order_id % 3], CASE part WHEN 0 THEN 10 ELSE o.amount - 10 END
FROM sales.orders AS o CROSS JOIN generate_series(0, 1) AS part
WHERE o.order_id > 1000;
INSERT INTO sales.payments (payment_id, order_id, paid_on, amount)
SELECT order_id, order_id, ordered_on + order_id % 5, amount
FROM sales.orders
WHERE paid AND order_id > 1000;
-- One worker reads a table from its first row to its last. Without this, PostgreSQL may share the work
-- between a few workers, and then the plan gets longer: you would also see Gather and Parallel Seq Scan.
ALTER TABLE sales.orders SET (parallel_workers = 0);
ALTER TABLE sales.lines SET (parallel_workers = 0);
ALTER TABLE sales.payments SET (parallel_workers = 0);
COMMIT;
\ir clean.sql
\echo shop is big
"""

CLEAN = r"""-- Drops every index that is not the index of a key, and counts the rows again for the planner. The rows stay as they are.
\set QUIET on
\set ON_ERROR_STOP on
SELECT format('DROP INDEX %s', i.indexrelid::regclass)
FROM pg_index AS i JOIN pg_class AS c ON c.oid = i.indrelid
WHERE c.relnamespace = 'sales'::regnamespace
    AND NOT EXISTS (SELECT 1 FROM pg_constraint AS k WHERE k.conindid = i.indexrelid)
\gexec
VACUUM (ANALYZE) sales.customers, sales.orders, sales.lines, sales.payments;
\echo only the indexes of the keys are left
"""

BACK = r"""-- Brings shop back to its few rows, as lecture twenty-two left it. You can run this file as often as you like.
-- After this lecture, use this file, and not back.sql of lecture twenty-two: that one is very slow when shop is big.
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP TABLE IF EXISTS sales.daily, sales.months;
TRUNCATE sales.orders, sales.customers;
ALTER TABLE sales.orders RESET (parallel_workers);
\ir ../../18/shop-queries/fill.sql
\ir ../../19/shop-joins/payments.sql
\ir ../../20/shop-totals/lines.sql
\ir ../../21/shop-rows/feed.sql
COMMIT;
\ir clean.sql
\echo shop is back
"""

QUERIES = {
    "order.sql": """EXPLAIN ANALYZE
SELECT line_id, product, amount
FROM sales.lines
WHERE order_id = 4242;
""",
    "week.sql": """EXPLAIN ANALYZE
SELECT payment_id, order_id, amount
FROM sales.payments
WHERE paid_on BETWEEN '2026-12-14' AND '2026-12-20';
""",
    "month.sql": """EXPLAIN ANALYZE
SELECT payment_id, amount
FROM sales.payments
WHERE to_char(paid_on, 'YYYY-MM') = '2026-11';
""",
    "top.sql": """EXPLAIN ANALYZE
SELECT order_id, amount
FROM sales.orders
ORDER BY amount DESC, order_id
LIMIT 10;
""",
    "paid.sql": """EXPLAIN ANALYZE
SELECT o.order_id, o.ordered_on, p.paid_on
FROM sales.orders AS o
JOIN sales.payments AS p ON p.order_id = o.order_id
WHERE o.customer_id = 777;
""",
}

TASK = """# Shop fast: the task

Make each query fast, and prove it. First: psql -f big.sql, and psql -f clean.sql to begin without any index of yours.

For each query, in this order:
1. Measure before you change anything: psql -f order.sql > before/order.txt
2. Write the index in indexes.sql, and run it: psql -f indexes.sql
3. Measure again: psql -f order.sql > after/order.txt
4. Add one line to claims.csv: the name, the rows, the time before, the time after.
   rows is the number of rows on the first line of the plan. The times are the numbers after Execution Time.
   Copy the times as they are in the two files. Nobody checks that your time is like the time of someone else.

Part one: find the rows
- order.sql: what is inside one order.
- week.sql: the payments of one week.

Part two: the plan has more in it
- month.sql: the payments of one month. It has an index that it cannot use. Change the query, not the answer.
- top.sql: the ten biggest orders. When you are done, the plan has no Sort left.
- paid.sql: a join: when did customer 777 pay? No table in it is read from its first row to its last.
- Every index in indexes.sql is used by one of the five queries. An index that nobody uses still costs, on every write.
- Everything is committed in Git.

The answer of a query never changes: a fast query with other rows is a wrong query.
The checker never touches shop. It makes a new database with the same rows, and measures there too, before and after.
Then it adds and removes rows: your query must still give the same answer as the query that you were given.
"""

project = {"big.sql": BIG, "clean.sql": CLEAN, "back.sql": BACK, **QUERIES, "claims.csv": "query,rows,before_ms,after_ms\n", "TASK.md": TASK}

if (HERE / "shop-fast").exists():
    print("STOPPED: shop-fast is already here. Nothing was changed.")
    sys.exit(1)

for name in ("shop-fast", "shop-fast/before", "shop-fast/after"):
    (HERE / name).mkdir()
for name, text in project.items():
    (HERE / "shop-fast" / name).write_text(text, encoding="ascii", newline="\n")

print("Made : shop-fast")
print("Data : made up")
