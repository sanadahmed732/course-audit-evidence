DROP SCHEMA IF EXISTS sales CASCADE;
CREATE SCHEMA sales;
CREATE TABLE sales.customers (
    customer_id integer PRIMARY KEY,
    name text NOT NULL,
    card text,
    joined_on date NOT NULL
);
