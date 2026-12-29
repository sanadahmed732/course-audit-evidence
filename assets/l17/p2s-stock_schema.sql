DROP SCHEMA IF EXISTS stock CASCADE;
CREATE SCHEMA stock;
CREATE TABLE stock.suppliers (
    supplier_id integer PRIMARY KEY,
    name text NOT NULL,
    code text,
    since date NOT NULL
);
CREATE TABLE stock.products (
    product_id integer PRIMARY KEY,
    supplier_id integer NOT NULL,
    name text NOT NULL,
    price numeric(10,2) NOT NULL
);
