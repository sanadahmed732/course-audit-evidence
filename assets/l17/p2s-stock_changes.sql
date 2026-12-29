ALTER TABLE stock.suppliers ADD UNIQUE (code);
ALTER TABLE stock.products ADD CHECK (price > 0);
ALTER TABLE stock.products ADD COLUMN active boolean NOT NULL DEFAULT true;
UPDATE stock.products SET price = 19.50 WHERE product_id = 2;
DELETE FROM stock.products WHERE product_id = 4;
