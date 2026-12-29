# Shop model: the task

Part one: the ERD of a shop that sells, delivers and buys
Finish erd.md. The four tables of the video stay: customers, orders, products, lines.
Add four more, with these names: drivers, payments, suppliers, supplies. supplies is the table in the middle.
These sentences come from the owner. Every one of them decides a line, a sign or a place.
1. A customer has many orders. A new customer has none yet. An order belongs to one customer.
2. An order has at least one line. A product is in many lines, or in none yet.
3. An order may be paid in parts, or not yet. Each payment is for one order.
4. A driver takes many orders. A new driver has none yet.
5. An order has no driver until it leaves the shop, and never more than one.
6. A supplier sells us many products. We write a supplier down only when he sells us at least one.
7. A product can come from many suppliers, or from none yet. Each supplier has his own cost for it.
Put each of these new facts in one table: paid_on, amount, cost, and a name and a phone for a driver and for a supplier.
- The keys of the new tables are driver_id, payment_id and supplier_id. supplies has no number of its own.
- Mark every key: PK, FK, or PK, FK for both. UK is up to you.
- The owner also wants to see the total of each order. Think about where it comes from before you write it.
- No other names. python draw_erd.py draws what you wrote, and start erd.html opens it.

Part two: the sheet of the purchases
buying.csv is one sheet: what the branch bought, from whom, and at what cost.
psql -d tanta -f buying.sql puts it in the table old.buying. Then write two files in the folder buying:
- psql -d tanta -f buying/tables.sql: makes the schema buying again, with four empty tables: suppliers, items, buys, buy_lines.
  The facts are: buy_id, bought_on, code, supplier, phone, item, unit, quantity, cost. No other names.
  Third normal form: a key may be in more than one table. Every other fact is in one table only.
  code and item never change, so they can be the keys. Every purchase has a supplier.
  The same item is never twice in one purchase. Nobody can delete a supplier or an item that a purchase still needs.
- psql -d tanta -f buying/fill.sql: moves everything from old.buying to the four tables. A second run doubles nothing.
  When a supplier has two phones or two names, the one with the newest bought_on is right.
- Every row and every pound of the sheet is in the four tables.
- Everything is committed in Git.
