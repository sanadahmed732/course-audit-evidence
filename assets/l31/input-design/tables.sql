-- Makes the database of the app, and the empty tables of the pipeline. You can run this file as often as you like: psql -d design -f tables.sql
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
DROP SCHEMA IF EXISTS shop, yesterday, later, work, report, control CASCADE;
CREATE SCHEMA shop;
CREATE SCHEMA yesterday;
CREATE SCHEMA later;
CREATE SCHEMA work;
CREATE SCHEMA report;
CREATE SCHEMA control;
-- The source. The app adds a line each time something happens to an order. written_at is when it wrote the line, in Cairo time. ordered_at is in UTC.
CREATE TABLE shop.branches (branch_id integer PRIMARY KEY, name text NOT NULL);
CREATE TABLE shop.orders (line_id integer PRIMARY KEY, order_id integer NOT NULL, branch_id integer, ordered_at timestamp NOT NULL, written_at timestamp NOT NULL,
    channel text NOT NULL, status text NOT NULL, items_amount numeric(10,2) NOT NULL);
CREATE TABLE shop.offers (offer_id integer PRIMARY KEY, name text NOT NULL, percent integer NOT NULL);
CREATE TABLE shop.reasons (reason_id integer PRIMARY KEY, reason text NOT NULL);
CREATE TABLE shop.drivers (driver_id integer PRIMARY KEY, area text NOT NULL, changed_at timestamp NOT NULL);
CREATE TABLE shop.stock (item_id integer PRIMARY KEY, pieces integer NOT NULL);
CREATE TABLE shop.visits (visit_id integer PRIMARY KEY, visited_at timestamp NOT NULL, page text NOT NULL);
CREATE TABLE shop.refunds (line_id integer PRIMARY KEY, refund_id integer NOT NULL, refunded_at timestamp NOT NULL, written_at timestamp NOT NULL, status text NOT NULL, amount numeric(10,2) NOT NULL);
-- The target, and what the pipeline remembers.
CREATE TABLE report.branches (LIKE shop.branches INCLUDING ALL);
CREATE TABLE report.offers (LIKE shop.offers INCLUDING ALL);
CREATE TABLE report.orders (order_id integer PRIMARY KEY, order_day date NOT NULL, branch text NOT NULL, status text NOT NULL, items_amount numeric(10,2) NOT NULL);
CREATE TABLE report.refunds (refund_id integer PRIMARY KEY, status text NOT NULL, amount numeric(10,2) NOT NULL);
CREATE TABLE control.watermarks (table_name text PRIMARY KEY, watermark timestamp NOT NULL);
CREATE TABLE control.checkpoints (job text PRIMARY KEY, done_until timestamp NOT NULL);
INSERT INTO control.watermarks VALUES ('orders', '-infinity'), ('refunds', '-infinity');
INSERT INTO shop.branches VALUES (1, 'Tanta'), (2, 'Alex'), (3, 'Cairo');
INSERT INTO shop.reasons VALUES (1, 'Damaged'), (2, 'Late'), (3, 'Wrong item'), (4, 'Other');
INSERT INTO shop.offers SELECT n, 'Offer ' || n, 5 + n * 7 % 6 * 5 FROM generate_series(1, 126) AS n WHERE n NOT IN (12, 40, 41, 77, 90, 118);
INSERT INTO shop.drivers SELECT n, (ARRAY['Center', 'East', 'West'])[1 + n % 3], timestamp '2026-02-01 09:00' + make_interval(days => n * 37 % 320, mins => n * 11) FROM generate_series(1, 62) AS n WHERE n NOT IN (17, 44);
INSERT INTO shop.stock SELECT n, n * 53 % 400 FROM generate_series(1, 900) AS n;
INSERT INTO shop.visits SELECT n, timestamp '2026-10-01 00:00' + n * interval '34 seconds', (ARRAY['/', '/offers', '/basket', '/orders'])[1 + n * 7 % 11 % 4] FROM generate_series(1, 200000) AS n;
-- What was there last night, to see what the app has deleted since then.
CREATE TABLE yesterday.offers AS SELECT n AS id FROM generate_series(1, 120) AS n;
CREATE TABLE yesterday.drivers AS SELECT n AS id FROM generate_series(1, 62) AS n;
CREATE TABLE yesterday.visits AS SELECT visit_id AS id FROM shop.visits WHERE visited_at <= '2026-12-17 21:00' ORDER BY visit_id DESC LIMIT 1;
CREATE TABLE yesterday.data_until (table_name text PRIMARY KEY, until timestamp NOT NULL);
INSERT INTO yesterday.data_until VALUES ('orders', '2026-12-17 22:00'), ('refunds', '2026-12-17 21:00'), ('visits', '2026-12-17 21:00'), ('drivers', '2026-12-17 21:00');
CREATE TEMP TABLE made AS
SELECT row_number() OVER (ORDER BY d, n)::integer AS id, timestamp '2026-01-01 10:00' + make_interval(days => d, mins => least(n * 960 / many + n * 7 % 9, 959)) AS cairo
FROM (SELECT d, 84 + d * 7 % 23 + CASE WHEN d % 7 IN (0, 1) THEN 25 ELSE 0 END AS many FROM generate_series(0, 352) AS d) AS days, LATERAL generate_series(0, many - 1) AS n;
CREATE TABLE later.orders AS
WITH orders AS (
    SELECT id, cairo, CASE WHEN id % 13000 = 777 THEN 'test' WHEN id * 7919::bigint % 100 < 60 THEN 'app' WHEN id * 7919::bigint % 100 < 86 THEN 'phone' ELSE 'web' END AS channel, id % 7 AS b,
        60 + id * 37::bigint % 97 * 3 + id % 4 * 0.25 AS items, id * 613::bigint % 100 AS h, id * 271::bigint % 100 < 20 AS twice
    FROM made
), steps AS (
    SELECT *, cairo + interval '1 minute' + step * make_interval(hours => 3 + (id % 60)) AS written
    FROM orders CROSS JOIN generate_series(0, 1) AS step
    WHERE step = 0 OR twice
)
SELECT row_number() OVER (ORDER BY written, id)::integer AS line_id, id AS order_id, CASE WHEN channel = 'web' THEN NULL WHEN b < 3 THEN 1 WHEN b < 5 THEN 2 ELSE 3 END AS branch_id,
    cairo AT TIME ZONE 'Africa/Cairo' AT TIME ZONE 'UTC' AS ordered_at, written AS written_at, channel,
    CASE WHEN step = 0 AND twice THEN 'on the way' WHEN h < 6 THEN 'cancelled' WHEN h < 9 THEN 'canceled' WHEN h < 11 THEN 'Cancelled' ELSE 'delivered' END AS status, items::numeric(10,2) AS items_amount
FROM steps
WHERE written <= '2026-12-19 22:00';
INSERT INTO shop.orders SELECT * FROM later.orders WHERE written_at <= '2026-12-18 22:00';
DELETE FROM later.orders WHERE written_at <= '2026-12-18 22:00';
INSERT INTO shop.refunds
SELECT row_number() OVER (ORDER BY written, n), n, asked, written, CASE WHEN step = 0 THEN 'asked' WHEN n % 6 = 0 THEN 'rejected' ELSE 'paid' END, 40 + n * 17 % 230
FROM (SELECT n, step, timestamp '2026-01-02 11:00' + n * interval '168 minutes' AS asked, timestamp '2026-01-02 11:02' + n * interval '168 minutes' + step * make_interval(hours => 5 + n % 70) AS written
    FROM generate_series(1, 3000) AS n, generate_series(0, 1) AS step) AS s
WHERE written <= '2026-12-18 21:00';
COMMIT;
\echo the app and the empty tables are ready
