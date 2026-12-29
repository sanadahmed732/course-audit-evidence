from pathlib import Path
file = Path("data/orders.csv").open(encoding="utf-8")
try:
    print(next(file).strip())
    int("two")
    file.close()
except ValueError:
    print("Closed :", file.closed)
