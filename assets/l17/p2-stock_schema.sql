DROP SCHEMA IF EXISTS stock CASCADE;
CREATE SCHEMA stock;
CREATE TABLE stock.suppliers (
    supplier_id integer PRIMARY KEY,
    name text NOT NULL,
    code text,
    since date NOT NULL
);
