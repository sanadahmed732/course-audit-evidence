DROP TABLE IF EXISTS mart.dim_product CASCADE;
CREATE TABLE mart.dim_product (
    product_key integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id integer NOT NULL UNIQUE,
    product text NOT NULL,
    unit text NOT NULL,
    category text NOT NULL,
    department text NOT NULL
);
INSERT INTO mart.dim_product (product_id, product, unit, category, department)
SELECT p.product_id, p.name, p.unit, c.name, d.name
FROM sales.products AS p
JOIN sales.categories AS c ON c.category_id = p.category_id
JOIN sales.departments AS d ON d.department_id = c.department_id
ORDER BY p.product_id;