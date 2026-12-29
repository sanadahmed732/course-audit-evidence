| beat | starts at (s) | lines |
|---|---|---|
| P03_SHEET | 8.218 | termfocus ; wait:500 ; psql -d tanta -f /c/course/25/shop-model/sheet.sql ; psql -d tanta -c "SELECT card, count(DISTINCT phone) FROM old.sheet GROUP BY card ORDER BY card" ; psql -d tanta -c "SELECT phone FROM old.sheet WHERE card = 'C04'" -c "BEGIN" -c "DELETE FROM old.sheet WHERE order_id = 4" -c "SELECT phone FROM old.sheet WHERE card = 'C04'" -c "ROLLBACK" |
| P05_NOTHIRD | 78.619 | termfocus ; wait:500 ; psql -d tanta -c "UPDATE old.sheet SET item_3 = 'Tea' WHERE order_id = 1" ; psql -d tanta -c "SELECT count(*) FROM old.sheet WHERE item_1 = 'Oil'" ; psql -d tanta -c "SELECT count(*) FROM old.sheet WHERE item_1 = 'Oil' OR item_2 = 'Oil'" |
| P07_CODE | 154.042 | termfocus ; wait:500 ; wait:400 ; ls |
| P07_WRITE | 183.286 | wait:900 ; newfile ; wait:900 ; typeat:DROP TABLE IF EXISTS old.first;
CREATE TABLE old.first AS
SELECT order_id, ordered_on, card, customer, phone, item_1 AS product, unit_1 AS unit, qty_1 AS quantity, price_1 AS price
FROM old.sheet
UNION ALL
SELECT order_id, ordered_on, card, customer, phone, item_2, unit_2, qty_2, price_2
FROM old.sheet
WHERE item_2 IS NOT NULL;
ALTER TABLE old.first ADD PRIMARY KEY (order_id, product); ; wait:500 ; save:C:/course/25/shop-model/first.sql ; wait:1200 ; termfocus ; wait:500 |
| P07_RUN | 238.107 | termfocus ; wait:500 ; psql -d tanta -f /c/course/25/shop-model/first.sql ; psql -d tanta -c "SELECT count(*) FROM old.first WHERE product = 'Oil'" ; psql -d tanta -c "SELECT order_id, customer, phone, product, unit, quantity, price FROM old.first ORDER BY order_id, product" |
| P09_SUGAR | 303.978 | termfocus ; wait:500 ; psql -d tanta -c "INSERT INTO old.first (product, unit) VALUES ('Sugar', 'kg')" |
| P09_WRITE | 364.257 | wait:600 ; newfile ; wait:900 ; typeat:DROP TABLE IF EXISTS old.products, old.lines, old.orders;
CREATE TABLE old.products AS SELECT DISTINCT product, unit FROM old.first;
CREATE TABLE old.lines AS SELECT order_id, product, quantity, price FROM old.first;
CREATE TABLE old.orders AS SELECT DISTINCT order_id, ordered_on, card, customer, phone FROM old.first;
ALTER TABLE old.products ADD PRIMARY KEY (product);
ALTER TABLE old.orders ADD PRIMARY KEY (order_id); ; wait:500 ; save:C:/course/25/shop-model/second.sql ; wait:1200 ; termfocus ; wait:500 |
| P09_RUN | 411.021 | termfocus ; wait:500 ; psql -d tanta -f /c/course/25/shop-model/second.sql ; psql -d tanta -c "INSERT INTO old.products (product, unit) VALUES ('Sugar', 'kg')" ; psql -d tanta -c "SELECT * FROM old.products ORDER BY product" |
| P11_WRITE | 488.235 | wait:600 ; newfile ; wait:900 ; typeat:BEGIN;
DROP TABLE IF EXISTS old.customers;
CREATE TABLE old.customers AS
SELECT DISTINCT card, customer, phone FROM old.orders;
ALTER TABLE old.customers ADD PRIMARY KEY (card);
ALTER TABLE old.orders DROP COLUMN customer, DROP COLUMN phone;
COMMIT; ; wait:500 ; save:C:/course/25/shop-model/third.sql ; wait:1200 ; termfocus ; wait:500 |
| P11_FAIL | 533.926 | termfocus ; wait:500 ; psql -d tanta -f /c/course/25/shop-model/third.sql |
| P11_FIX | 593.456 | wait:600 ; open:third.sql ; wait:1200 ; key:^{HOME} ; wait:200 ; key:{DOWN} ; wait:80 ; key:{DOWN} ; wait:80 ; key:{DOWN} ; wait:80 ; key:{END} ; wait:200 ; key:+{HOME} ; wait:200 ; typeat:SELECT DISTINCT ON (card) card, customer, phone FROM old.orders ORDER BY card, ordered_on DESC; ; wait:400 ; key:^s ; wait:1200 ; termfocus ; wait:500 |
| P11_RUN | 628.854 | termfocus ; wait:500 ; psql -d tanta -f /c/course/25/shop-model/third.sql ; psql -d tanta -c "SELECT * FROM old.customers ORDER BY card" |
| P12_LOST | 699.766 | termfocus ; wait:500 ; psql -d tanta -f /c/course/25/shop-model/tables.sql ; psql -d tanta -f /c/course/25/shop-model/move.sql ; psql -d tanta -c "SELECT count(*), sum(quantity * price) FROM old.first" ; psql -d tanta -c "SELECT count(*), sum(quantity * price) FROM sales.lines" ; psql -d tanta -f /c/course/25/shop-model/lost.sql |
| P17_CHECK | 804.011 | termfocus ; wait:500 ; python /c/course/check_model.py --part 2 |
| P17_FIX1 | 870.142 | wait:600 ; open:25/shop-model/buying/tables.sql ; wait:1200 ; key:^{HOME} ; wait:200 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{END} ; wait:200 ; key:+{HOME} ; wait:200 ; typeat:    code text NOT NULL REFERENCES buying.suppliers ; wait:400 ; key:{DOWN} ; wait:150 ; key:+{END} ; wait:150 ; key:{BACKSPACE} ; wait:200 ; key:^s ; wait:1200 ; termfocus ; wait:400 |
| P17_FIX2 | 916.306 | wait:600 ; open:25/shop-model/buying/fill.sql ; wait:1200 ; key:^{HOME} ; wait:200 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{DOWN} ; wait:70 ; key:{END} ; wait:200 ; key:+{HOME} ; wait:200 ; typeat:INSERT INTO buying.buys (buy_id, bought_on, code) ; wait:400 ; key:{DOWN} ; wait:150 ; key:{END} ; wait:150 ; key:+{HOME} ; wait:200 ; typeat:SELECT buy_id, bought_on, code FROM old.buying; ; wait:400 ; key:^s ; wait:1200 ; termfocus ; wait:500 |
| P17_GIT | 960.778 | termfocus ; wait:500 ; cd /c/course/25/shop-model && git add . ; cd /c/course/25/shop-model && git commit -m "Keep the phone in one place" |
| P17_CHECK2 | 1036.677 | termfocus ; wait:500 ; python /c/course/check_model.py --part 2 |
| P01_EVERYWHERE | 1093.899 | termfocus ; wait:500 ; source /c/course/17/shop-db/pg.env ; psql -d tanta -f /c/course/25/shop-model/again.sql ; psql -d tanta -c "UPDATE sales.customers SET phone = '010-0011' WHERE card = 'C01'" ; psql -d tanta -f /c/course/25/shop-model/again.sql |
