-- Puts sheet.csv in one table, old.sheet, just as it is. You can run this file as often as you like.
\set QUIET on
\set ON_ERROR_STOP on
SET client_min_messages = warning;
BEGIN;
CREATE SCHEMA IF NOT EXISTS old;
DROP TABLE IF EXISTS old.sheet;
CREATE TABLE old.sheet (order_id integer, ordered_on date, card text, customer text, phone text,
    item_1 text, unit_1 text, qty_1 integer, price_1 numeric(10,2), item_2 text, unit_2 text, qty_2 integer, price_2 numeric(10,2));
\copy old.sheet FROM 'sheet.csv' CSV HEADER
COMMIT;
\echo sheet.csv is in old.sheet
