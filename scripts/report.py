# Daily orders report. Screen output is ASCII only.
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

text = "\n".join(lines)
print(text)

logs = PROJECT / "logs"
logs.mkdir(exist_ok=True)
(logs / "report.txt").write_text(text + "\n", encoding="ascii")
