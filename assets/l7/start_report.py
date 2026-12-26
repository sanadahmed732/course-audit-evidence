# Makes the two practice projects for lecture seven. All data is made up (seed 2027).
# Screen output is ASCII only.
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHOP = HERE / "shop-report"
OLD = HERE / "old-report"
PRODUCTS = ["Rice 5 kg", "Tea 250 g", "Sugar 1 kg", "Oil 1 L", "Pasta 400 g"]

OLD_REPORT = '''# The daily report. It works, but the whole program is in one file.
# Screen output is ASCII only.
orders = []
while True:
    text = input()
    if not text:
        break
    product, quantity = text.split(",")
    orders.append((product, int(quantity)))

units = {}
for product, quantity in orders:
    units[product] = units.get(product, 0) + quantity

total = 0
best = "none"
biggest = 0
for product, number in units.items():
    total += number
    if number > biggest:
        best = product
        biggest = number

if total >= 100:
    day = "Big day"
else:
    day = "Quiet day"

print("Daily report")
print(f"Orders : {len(orders)}")
print(f"Units : {total}")
for product, number in units.items():
    print(f"{product} : {number}")
print(f"Best : {best}")
print(f"Day : {day}")
'''


def make_orders():
    """The same 12 orders as in lectures three to six."""
    numbers = random.Random(2027)
    orders = []
    for _ in range(12):
        product = PRODUCTS[int(numbers.random() * len(PRODUCTS))]
        quantity = 1 + int(numbers.random() * 20)
        numbers.random()  # paid or not, not needed here
        orders.append(f"{product},{quantity}")
    return orders


for folder in (SHOP, OLD):
    if folder.exists():
        print(f"STOPPED: {folder.name} is already here. Nothing was changed.")
        sys.exit(1)

# One order on each line, then one empty line that means the end.
orders_text = "\n".join(make_orders() + ["", ""])
files = {
    SHOP / "data" / "orders.txt": orders_text,
    OLD / "data" / "orders.txt": orders_text,
    OLD / "old_report.py": OLD_REPORT,
}
(SHOP / "scripts").mkdir(parents=True)
for path, text in files.items():
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")

print("Made : shop-report")
print("Made : old-report")
print("Data : made up, seed 2027")