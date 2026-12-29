from pathlib import Path
file = Path("data/orders.csv").open(encoding="utf-8")
try:
    with file:
        print(next(file).strip())
        int("two")
except ValueError:
    print("Closed :", file.closed)
