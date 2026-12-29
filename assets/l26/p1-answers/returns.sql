BEGIN;
DROP TABLE IF EXISTS mart.fact_returns, mart.fact_pickups, mart.dim_reason;
CREATE TABLE mart.dim_reason (
    reason_key integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    reason_id integer NOT NULL UNIQUE,
    reason text NOT NULL
);
INSERT INTO mart.dim_reason (reason_id, reason) VALUES (0, 'Not written');
INSERT INTO mart.dim_reason (reason_id, reason) SELECT reason_id, reason FROM returned.reasons ORDER BY reason_id;
CREATE TABLE mart.fact_returns (
    slip_id integer NOT NULL,
    product_key integer NOT NULL REFERENCES mart.dim_product,
    day date NOT NULL REFERENCES mart.dim_day,
    customer_key integer NOT NULL REFERENCES mart.dim_customer,
    branch_key integer NOT NULL REFERENCES mart.dim_branch,
    reason_key integer NOT NULL REFERENCES mart.dim_reason,
    quantity integer NOT NULL,
    amount numeric(10,2) NOT NULL,
    PRIMARY KEY (slip_id, product_key)
);
INSERT INTO mart.fact_returns (slip_id, product_key, day, customer_key, branch_key, reason_key, quantity, amount)
SELECT l.slip_id, p.product_key, s.returned_on, c.customer_key, b.branch_key, r.reason_key, l.quantity, l.amount
FROM returned.lines AS l
JOIN returned.slips AS s ON s.slip_id = l.slip_id
JOIN sales.orders AS o ON o.order_id = s.order_id
JOIN mart.dim_product AS p ON p.product_id = l.product_id
JOIN mart.dim_customer AS c ON c.customer_id = coalesce(o.customer_id, 0)
JOIN mart.dim_branch AS b ON b.branch_id = o.branch_id
JOIN mart.dim_reason AS r ON r.reason_id = coalesce(s.reason_id, 0);
CREATE TABLE mart.fact_pickups (
    slip_id integer PRIMARY KEY,
    day date NOT NULL REFERENCES mart.dim_day,
    customer_key integer NOT NULL REFERENCES mart.dim_customer,
    branch_key integer NOT NULL REFERENCES mart.dim_branch,
    reason_key integer NOT NULL REFERENCES mart.dim_reason,
    pickup_fee numeric(10,2) NOT NULL
);
INSERT INTO mart.fact_pickups (slip_id, day, customer_key, branch_key, reason_key, pickup_fee)
SELECT s.slip_id, s.returned_on, c.customer_key, b.branch_key, r.reason_key, s.pickup_fee
FROM returned.slips AS s
JOIN sales.orders AS o ON o.order_id = s.order_id
JOIN mart.dim_customer AS c ON c.customer_id = coalesce(o.customer_id, 0)
JOIN mart.dim_branch AS b ON b.branch_id = o.branch_id
JOIN mart.dim_reason AS r ON r.reason_id = coalesce(s.reason_id, 0);
COMMIT;
