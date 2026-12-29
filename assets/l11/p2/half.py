from pathlib import Path
with Path("out/report.csv").open("w", encoding="utf-8", newline="") as file:
    file.write("order,quantity\n")
    file.write("1,3\n")
    int("two")
