from pathlib import Path
root = Path(__file__).resolve().parent.parent
path = root / "data" / "orders.txt"
lines = path.read_text(encoding="utf-8").splitlines()
print(len(lines), lines[0])
