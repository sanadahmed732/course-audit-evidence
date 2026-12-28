# Stock: the task

Two tables that relate to each other, in the database shop: suppliers, and the products they send.
You write the files. The words below say what each column holds. The types are your decision.

Part one
- stock_schema.sql makes the schema stock, and in it the table stock.suppliers.
  Its first line is: DROP SCHEMA IF EXISTS stock CASCADE;
  supplier_id  the number of the supplier. It is the primary key
  name         always there
  code         the code on the papers of the supplier, such as 0042. The zeros are part of it. It may be empty
  since        the day we started with this supplier. Always there
- stock_data.sql adds three suppliers:
  1, Delta Foods, 0042, 2024-03-10
  2, Nile Paper, 0107, 2025-01-22
  3, Cairo Oils, no code yet, 2026-06-05
- Run the two files on the database shop.

Part two
- stock_schema.sql also makes the table stock.products:
  product_id   the number of the product. It is the primary key
  supplier_id  always there, and always a supplier that is in stock.suppliers
  name         always there
  price        money, with two digits after the point. Always there
- stock_data.sql also adds four products, as product, supplier, name, price:
  1, 1, Rice 5 kg, 210.50
  2, 1, Pasta 400 g, 18.00
  3, 2, Notebook, 35.25
  4, 3, Oil 1 L, 80.00
- stock_changes.sql changes what is there:
  no two suppliers have the same code
  a price is more than 0
  a new column in products, active: yes or no, always there, and yes when nobody says
  the price of product 2 is now 19.50
  product 4 is gone
- stock_read.sql reads every column of the products of supplier 1.
- stock_refused.sql has one INSERT that the foreign key must refuse.
  The line above it starts with -- and says why it is good that it is refused.
- Run schema, data and changes on the database shop, in this order.
- Everything is committed in Git, and pg.env is not.
