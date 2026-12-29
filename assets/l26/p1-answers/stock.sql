DROP TABLE IF EXISTS mart.fact_stock;
CREATE TABLE mart.fact_stock (
    day date NOT NULL REFERENCES mart.dim_day,
    branch_key integer NOT NULL REFERENCES mart.dim_branch,
    product_key integer NOT NULL REFERENCES mart.dim_product,
    on_hand integer NOT NULL,
    PRIMARY KEY (day, branch_key, product_key)
);
INSERT INTO mart.fact_stock (day, branch_key, product_key, on_hand)
SELECT s.counted_on, b.branch_key, p.product_key, s.on_hand
FROM sales.stock AS s
JOIN mart.dim_branch AS b ON b.branch_id = s.branch_id
JOIN mart.dim_product AS p ON p.product_id = s.product_id;
