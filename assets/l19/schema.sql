-- The shop database as lecture seventeen and eighteen left it: the schema sales, the two tables,
-- and then the rows of fill.sql. Made up data only.
DROP SCHEMA IF EXISTS sales CASCADE;
CREATE SCHEMA sales;
CREATE TABLE sales.customers (
    customer_id integer PRIMARY KEY,
    name        text NOT NULL,
    card        text,
    joined_on   date NOT NULL
);
CREATE TABLE sales.orders (
    order_id    integer PRIMARY KEY,
    customer_id integer NOT NULL REFERENCES sales.customers (customer_id),
    ordered_on  date NOT NULL,
    amount      numeric(10,2) NOT NULL CHECK (amount > 0),
    paid        boolean NOT NULL
);
