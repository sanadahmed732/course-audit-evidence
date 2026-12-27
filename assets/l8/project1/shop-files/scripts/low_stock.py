import csv
from pathlib import Path
with Path("data/stock.csv").open(encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))
low = [row for row in rows if int(row["units"]) < 10]
Path("out").mkdir(exist_ok=True)
with Path("out/low_stock.csv").open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, ["product", "name", "units"])
    writer.writeheader()
    writer.writerows(low)
