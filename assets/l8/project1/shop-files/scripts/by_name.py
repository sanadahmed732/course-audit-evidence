import csv
from pathlib import Path
path = Path("data/orders.csv")
with path.open(encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))
print(int(rows[0]["quantity"]) + int(rows[1]["quantity"]))
