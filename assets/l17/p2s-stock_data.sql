INSERT INTO stock.suppliers (supplier_id, name, code, since) VALUES
    (1, 'Delta Foods', '0042', '2024-03-10'),
    (2, 'Nile Paper', '0107', '2025-01-22'),
    (3, 'Cairo Oils', NULL, '2026-06-05');
INSERT INTO stock.products (product_id, supplier_id, name, price) VALUES
    (1, 1, 'Rice 5 kg', 210.50),
    (2, 1, 'Pasta 400 g', 18.00),
    (3, 2, 'Notebook', 35.25),
    (4, 3, 'Oil 1 L', 80.00);
