# Makes the practice project for lecture eight. All data is made up.
# This file and its screen output are ASCII only. Arabic names are written as codes.
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-files"

RICE = "\u0623\u0631\u0632"
TEA = "\u0634\u0627\u064a"
OIL = "\u0632\u064a\u062a"
SUGAR = "\u0633\u0643\u0631"
PASTA = "\u0645\u0643\u0631\u0648\u0646\u0629"
CHEESE = "\u062c\u0628\u0646\u0629"

# The same 12 orders as in lectures three to seven (seed 2027).
DAY = """Rice 5 kg,10
Tea 250 g,9
Rice 5 kg,4
Tea 250 g,14
Oil 1 L,7
Oil 1 L,19
Sugar 1 kg,5
Tea 250 g,7
Sugar 1 kg,4
Tea 250 g,15
Pasta 400 g,16
Pasta 400 g,2
"""

ORDERS = """order,product,quantity
1,Rice 5 kg,10
2,"Cheese, white",3
3,Tea 250 g,19
4,"Cheese, white",12
5,Oil 1 L,7
"""

STOCK = f"""product,name,units
Rice 5 kg,{RICE},14
Tea 250 g,{TEA},45
Oil 1 L,{OIL},9
"Cheese, white",{CHEESE},3
Sugar 1 kg,{SUGAR},10
Pasta 400 g,{PASTA},8
"""

SHOP = """{
  "name": "Corner shop",
  "open": true,
  "phone": null,
  "days": ["Sat", "Sun", "Mon"]
}
"""

BROKEN = """{
  "name": "Corner shop",
  "open": true,
}
"""

RETURNS = """{"product": "Tea 250 g", "quantity": 2}
{"product": "Oil 1 L", "quantity": 1}
{"product": "Cheese, white", "quantity": 4}
"""

PRICES = {
    "Rice 5 kg": 180,
    "Tea 250 g": 65,
    "Oil 1 L": 90,
    "Sugar 1 kg": 35,
    "Cheese, white": 120,
}

NEW_ORDERS = """order,product,quantity,date
1,Rice 5 kg,3,9/12/2026
2,Tea 250 g,,9/12/2026
3,"Cheese, white",2,10/12/2026
4,Oil 1 L,two,10/12/2026
5,Honey 1 kg,1,11/12/2026
6,Sugar 1 kg,4,25/11/2026
7,Rice 5 kg,1,5/1/2027
8,Tea 250 g,0,20/12/2026
"""

README = """# Clean orders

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
"""

if PROJECT.exists():
    print("STOPPED: shop-files is already here. Nothing was changed.")
    sys.exit(1)

files = {
    "README.md": README.encode("ascii"),
    "data/orders.txt": DAY.encode("ascii"),
    "data/orders.csv": ORDERS.encode("ascii"),
    "data/excel_orders.csv": ORDERS.encode("utf-8-sig"),
    "data/name.txt": RICE.encode("utf-8"),
    "data/old_name.txt": RICE.encode("cp1256"),
    "data/stock.csv": STOCK.encode("utf-8"),
    "data/shop.json": SHOP.encode("ascii"),
    "data/broken.json": BROKEN.encode("ascii"),
    "data/returns.jsonl": RETURNS.encode("ascii"),
    "data/prices.json": (json.dumps(PRICES, indent=2) + "\n").encode("ascii"),
    "data/new_orders.csv": NEW_ORDERS.encode("ascii"),
}
(PROJECT / "scripts").mkdir(parents=True)
for name, content in files.items():
    path = PROJECT / name
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(content)

print("Made : shop-files")
print("Data : made up")