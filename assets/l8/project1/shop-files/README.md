# Clean orders

Read data/new_orders.csv. Its dates are day/month/year.
Read data/prices.json. It has the price of each product.

The first reason that fits an order:
- missing   a field is empty
- quantity  not a whole number, or less than 1
- product   not in prices.json
- date      after 20/12/2026

Write out/clean.jsonl. Each good order is one json.dumps(row):
{"order": "1", "product": "Rice 5 kg", "quantity": 3, "date": "2026-12-09", "total": 540}

Write out/rejected.csv. The other orders as they came, and a last column: reason.
