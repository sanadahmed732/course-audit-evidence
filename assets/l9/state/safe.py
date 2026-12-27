import csv
from pathlib import Path
def read_rows():
    with Path("data/orders.csv").open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))
def get_quantity(row):
    quantity = int(row["quantity"])
    if quantity < 1:
        raise ValueError(f"quantity must be 1 or more, not {quantity}")
    return quantity
def add_up(rows):
    total = 0
    for row in rows:
        try:
            total += get_quantity(row)
        except ValueError as error:
            print("Skipped", row["order"], ":", error)
    return total
print("Units :", add_up(read_rows()))
