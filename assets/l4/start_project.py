# Makes the practice project for this lecture. All data is made up (seed 2027).
# Screen output is ASCII only.
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE / "orders-report"
LEAK_TEST = HERE / "leak-test"
PRODUCTS = ["Rice 5 kg", "Tea 250 g", "Sugar 1 kg", "Oil 1 L", "Pasta 400 g"]

ENV = """# Practice only. This password is made up.
ORDERS_PASSWORD=practice-only-2027
"""

ENV_EXAMPLE = """# Copy this file, name the copy .env, and write your own password.
ORDERS_PASSWORD=
"""

REPORT = '''# Daily orders report. Screen output is ASCII only.
import csv
from pathlib import Path

# Change these lines to change the report.
ONLY_PAID = False
SHOW_UNITS = False
SHOW_BIGGEST = False

PROJECT = Path(__file__).resolve().parent.parent

with open(PROJECT / "data" / "orders.csv", encoding="ascii", newline="") as file:
    orders = list(csv.DictReader(file))


name = "Orders"
if ONLY_PAID:
    orders = [order for order in orders if order["paid"] == "yes"]
    name = "Paid orders"

lines = [f"{name:<13}: {len(orders)}"]
if SHOW_UNITS:
    units = sum(int(order["quantity"]) for order in orders)
    lines.append(f"{'Units':<13}: {units}")
if SHOW_BIGGEST:
    big = max(orders, key=lambda order: int(order["quantity"]))
    lines.append(f"{'Biggest order':<13}: {big['order_id']}, {big['quantity']} units")

text = "\\n".join(lines)
print(text)

logs = PROJECT / "logs"
logs.mkdir(exist_ok=True)
(logs / "report.txt").write_text(text + "\\n", encoding="ascii")
'''


def make_orders():
    """The same 12 orders as the practice system in lecture three."""
    numbers = random.Random(2027)
    rows = ["order_id,product,quantity,paid"]
    for order_id in range(1001, 1013):
        product = PRODUCTS[int(numbers.random() * len(PRODUCTS))]
        quantity = 1 + int(numbers.random() * 20)
        paid = "yes" if numbers.random() < 0.7 else "no"
        rows.append(f"{order_id},{product},{quantity},{paid}")

    return "\n".join(rows) + "\n"


for folder in (PROJECT, LEAK_TEST):
    if folder.exists():
        print(f"STOPPED: {folder.name} is already here. Nothing was changed.")
        sys.exit(1)

files = {
    PROJECT / "data" / "orders.csv": make_orders(),
    PROJECT / "scripts" / "report.py": REPORT,
    PROJECT / ".env": ENV,
    PROJECT / ".env.example": ENV_EXAMPLE,
    LEAK_TEST / ".env": ENV,
}
for path, text in files.items():
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii")

print("Made : orders-report")
print("Made : leak-test")
print("Data : made up, seed 2027")
