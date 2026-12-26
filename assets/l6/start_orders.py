# Makes the practice project for lecture six. All data is made up (seed 2027).
# Screen output is ASCII only.
import random
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-orders"
PRODUCTS = ["Rice 5 kg", "Tea 250 g", "Sugar 1 kg", "Oil 1 L", "Pasta 400 g"]


def make_orders():
    """The same 12 orders as in lectures three, four and five."""
    numbers = random.Random(2027)
    orders = []
    for _ in range(12):
        product = PRODUCTS[int(numbers.random() * len(PRODUCTS))]
        quantity = 1 + int(numbers.random() * 20)
        numbers.random()  # paid or not, not needed here
        orders.append((product, quantity))
    return orders


if PROJECT.exists():
    print("STOPPED: shop-orders is already here. Nothing was changed.")
    sys.exit(1)

(PROJECT / "data").mkdir(parents=True)
(PROJECT / "scripts").mkdir()

orders = make_orders()
files = {
    "quantities.txt": [str(quantity) for _, quantity in orders],
    "products.txt": [product for product, _ in orders],
    "orders.txt": [f"{product},{quantity}" for product, quantity in orders],
}
for name, lines in files.items():
    # One value on each line, then one empty line that means the end.
    text = "\n".join(lines + ["", ""])
    (PROJECT / "data" / name).write_text(text, encoding="ascii", newline="\n")

print("Made : shop-orders")
print("Data : made up, seed 2027")
print("Your turn : scripts is empty")