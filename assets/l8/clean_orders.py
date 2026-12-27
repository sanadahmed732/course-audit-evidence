import csv
import json
from datetime import datetime
from pathlib import Path

PRICES = json.loads(Path("data/prices.json").read_text(encoding="utf-8"))
LAST_DAY = datetime.strptime("20/12/2026", "%d/%m/%Y")

def read_date(text):
    return datetime.strptime(text, "%d/%m/%Y")

def find_problem(row):
    if "" in row.values():
        return "missing"
    if not row["quantity"].isdigit() or int(row["quantity"]) < 1:
        return "quantity"
    if row["product"] not in PRICES:
        return "product"

    if row["date"] > LAST_DAY.strftime("%d/%m/%Y"):
        return "date"
    return ""

good = []
bad = []
rows = list(csv.DictReader(Path("data/new_orders.csv").open(encoding="utf-8", newline="")))
for row in rows:
    quantity = row["quantity"]
    record = {
        "quantity": str(quantity),
        "order": row["order"],
        "product": row["product"],
        "date": read_date(row["date"]).date().isoformat(),
        "total": int(quantity) * PRICES.get(row["product"], 0) if quantity.isdigit() else 0,
    }
    reason = find_problem(row)
    if reason:
        bad.append(dict(row, reason=reason))
        continue
    good.append(record)

Path("out").mkdir(exist_ok=True)
with Path("out/clean.jsonl").open("w", encoding="utf-8", newline="") as out:
    for record in good:
        out.write(json.dumps(record) + "\n")

with Path("out/rejected.csv").open("w", encoding="utf-8", newline="") as out:
    writer = csv.DictWriter(out, ["order", "product", "quantity", "date", "reason"])
    writer.writeheader()
    writer.writerows(bad)
