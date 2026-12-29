DROP TABLE IF EXISTS mart.fact_sales;
CREATE TABLE mart.fact_sales (
    order_id integer NOT NULL,
    product_key integer NOT NULL REFERENCES mart.dim_product,
    day date NOT NULL REFERENCES mart.dim_day,
    customer_key integer NOT NULL REFERENCES mart.dim_customer,
    branch_key integer NOT NULL REFERENCES mart.dim_branch,
    quantity integer NOT NULL,
    amount numeric(10,2) NOT NULL,
    PRIMARY KEY (order_id, product_key)
);
INSERT INTO mart.fact_sales (order_id, product_key, day, customer_key, branch_key, quantity, amount)
SELECT l.order_id, p.product_key, o.ordered_on, c.customer_key, b.branch_key, l.quantity, l.quantity * l.price
FROM sales.lines AS l
JOIN sales.orders AS o ON o.order_id = l.order_id
JOIN mart.dim_product AS p ON p.product_id = l.product_id
JOIN mart.dim_customer AS c ON c.customer_id = coalesce(o.customer_id, 0)
JOIN mart.dim_branch AS b ON b.branch_id = o.branch_id;
