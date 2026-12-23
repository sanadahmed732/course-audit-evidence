# Puts the ready scripts of lecture five, part one, in shop-tools/scripts. Run it once from /c/course/05, before page 23:
#   python start_part_one.py              both. If one of them is already there, it stops and changes nothing
#   python start_part_one.py discount     only that one, new again, over the old one
# start_practice.py has to run before it. Screen output is ASCII only.
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-tools"

# Line 3 is wrong on purpose. Page 23_check_boxes repairs it.
BOXES = """pieces = int(input("Pieces: "))
size = int(input("Box size: "))
print(f"Boxes : {pieces / size}")
print(f"Left : {pieces % size}")
"""

DISCOUNT = """price = float(input("Price: "))
percent = float(input("Percent: "))
save = price * percent / 100
print(f"You save : {save:.2f}")
print(f"You pay : {price - save:.2f}")
"""

project = {"scripts/boxes.py": BOXES, "scripts/discount.py": DISCOUNT}

if not (PROJECT / "scripts").is_dir():
    print("STOPPED: there is no shop-tools/scripts here. Run start_practice.py first.")
    sys.exit(1)

if len(sys.argv) > 1:
    wanted = [f"scripts/{name.removesuffix('.py')}.py" for name in sys.argv[1:]]
    if not set(wanted) <= set(project):

        print("STOPPED: the names are boxes and discount. Nothing was changed.")
        sys.exit(1)
else:
    wanted = list(project)
    already = [name for name in wanted if (PROJECT / name).exists()]
    if already:
        print("STOPPED: already here: " + ", ".join(already) + ". Nothing was changed.")
        sys.exit(1)

for name in wanted:
    (PROJECT / name).write_text(project[name], encoding="ascii", newline="\n")
    print(f"Made  : {name}")
