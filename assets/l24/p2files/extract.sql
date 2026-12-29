\copy (SELECT order_id, customer_id, ordered_on, amount, paid FROM sales.orders ORDER BY order_id) TO 'lake/orders.csv' CSV HEADER
\copy (SELECT line_id, order_id, product, region, amount FROM sales.lines ORDER BY line_id) TO 'lake/lines.csv' CSV HEADER
