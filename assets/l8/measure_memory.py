# Compares two ways of reading the same big file: all at once, and line by line.
# This file and its screen output are ASCII only.
import tempfile
import tracemalloc
from pathlib import Path

LINES = 200000
PRODUCTS = ("Rice 5 kg", "Tea 250 g", "Oil 1 L", "Sugar 1 kg", "Pasta 400 g", "Cheese white")
NOTE = "delivered from the Cairo warehouse in 3 days"


def make(folder):
    path = Path(folder) / "big.csv"
    with path.open("w", encoding="utf-8", newline="") as file:
        file.write("product,units,price,note\n")
        for number in range(LINES):
            product = PRODUCTS[number % 6]
            file.write(f"{product},{number % 90 + 1},{number % 300 + 20},{NOTE}\n")
    return path


def whole(path):
    text = path.read_text(encoding="utf-8")
    rows = [line.split(",") for line in text.splitlines()[1:]]
    return sum(int(row[1]) for row in rows)


def one_by_one(path):
    total = 0
    with path.open(encoding="utf-8") as file:
        next(file)
        for line in file:
            row = line.rstrip("\n").split(",")
            total += int(row[1])
    return total


def peak_of(work, path):
    tracemalloc.start()
    tracemalloc.reset_peak()
    answer = work(path)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return answer, peak / (1024 * 1024)


with tempfile.TemporaryDirectory() as folder:
    path = make(folder)
    size = path.stat().st_size / (1024 * 1024)
    first, whole_peak = peak_of(whole, path)
    second, line_peak = peak_of(one_by_one, path)

print(f"Lines        : {LINES}")
print(f"File size    : {size:.1f} MB")
print(f"Whole file   : about {whole_peak:.0f} MB of memory")
print(f"Line by line : {line_peak:.1f} MB of memory")
print(f"Same answer  : {'yes' if first == second else 'no'}")
