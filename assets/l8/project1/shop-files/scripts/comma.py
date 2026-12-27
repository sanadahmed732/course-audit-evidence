from pathlib import Path
for line in Path("data/orders.csv").read_text(encoding="utf-8").splitlines():
    print(line.split(","))
