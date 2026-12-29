-- Copies the lines of the source as they are, after one moment and until another one. It corrects nothing.
DROP TABLE IF EXISTS work.new_orders;
CREATE TABLE work.new_orders AS
SELECT * FROM :source.orders
