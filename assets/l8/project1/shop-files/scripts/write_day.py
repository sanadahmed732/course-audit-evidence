from pathlib import Path
Path("out").mkdir(exist_ok=True)
with Path("out/day.txt").open("w", encoding="utf-8") as file:
    file.write("Orders : 12\n")
    file.write("Units : 112\n")
