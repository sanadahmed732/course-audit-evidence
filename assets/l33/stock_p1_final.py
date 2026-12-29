# Loads every new stock count of stockbox/: python stock.py
import csv
import json
from pathlib import Path

from keep import loaded, refuse, save_clean, save_rejects, write_log

BOX = Path("stockbox")
ENDINGS = (".csv", ".jsonl")


def read(path):
    if path.suffix == ".csv":
        with open(path, encoding="utf-8-sig", newline="") as file:
            return list(csv.DictReader(file, delimiter=";"))
    with open(path, encoding="utf-8") as file:
        return [json.loads(line) for line in file]


done = loaded()
for path in sorted(BOX.iterdir()):
    ours = path.name.startswith("stock_") and path.suffix in ENDINGS
    if ours and path.name not in done:
        rows = read(path)
        save_clean(path, rows)
        write_log(path, rows)
