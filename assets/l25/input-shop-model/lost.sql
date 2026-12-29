-- The rows that were in the sheet, and that the four tables do not give back.
SELECT order_id, ordered_on, card, customer, phone, product, unit, quantity, price
FROM old.first
EXCEPT
SELECT o.order_id, o.ordered_on, c.card, c.name AS customer, c.phone, p.name AS product, p.unit, l.quantity, l.price
FROM sales.orders AS o
JOIN sales.customers AS c ON c.customer_id = o.customer_id
JOIN sales.lines AS l ON l.order_id = o.order_id
JOIN sales.products AS p ON p.product_id = l.product_id
ORDER BY order_id, product;
