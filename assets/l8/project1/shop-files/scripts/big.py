import csv
from pathlib import Path
path = Path("data/orders.csv")
with path.open(encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))
big = [row for row in rows if int(row["quantity"]) >= 10]
with Path("out/big.csv").open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, ["order", "product", "quantity"])
    writer.writeheader()
    writer.writerows(big)
