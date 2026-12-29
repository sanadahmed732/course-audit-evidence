-- A try: the phone is the key of the customer. You can run this file as often as you like.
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
