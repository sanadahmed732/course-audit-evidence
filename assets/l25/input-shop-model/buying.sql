-- Puts buying.csv in one table, old.buying, just as it is. You can run this file as often as you like.
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
CREATE SCHEMA IF NOT EXISTS old;
DROP TABLE IF EXISTS old.buying;
CREATE TABLE old.buying (buy_id integer, bought_on date, code text, supplier text, phone text,
    item_1 text, unit_1 text, qty_1 integer, cost_1 numeric(10,2), item_2 text, unit_2 text, qty_2 integer, cost_2 numeric(10,2));
\copy old.buying FROM 'buying.csv' CSV HEADER
COMMIT;
\echo buying.csv is in old.buying
