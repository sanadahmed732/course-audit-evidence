import csv
from pathlib import Path
path = Path("data/excel_orders.csv")
with path.open(encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))
print(list(rows[0]))
