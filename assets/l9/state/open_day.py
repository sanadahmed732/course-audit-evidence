from pathlib import Path
try:
    text = Path("data/orders.csv").read_text(encoding="utf-8")
except FileNotFoundError as error:
    print("No file :", error.filename)
else:
    print("Lines :", len(text.splitlines()))
finally:
    print("Done")
