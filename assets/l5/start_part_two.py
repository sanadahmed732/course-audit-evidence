# Puts the ready scripts of lecture five, part two, in shop-tools/scripts. Run it once from /c/course/05, before part two:
#   python start_part_two.py                all four. If one of them is already there, it stops and changes nothing
#   python start_part_two.py big_orders     only that one, new again, over the old one
# start_practice.py of part one has to run before it. Screen output is ASCII only.
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-tools"

SIZE = """quantity = int(input("Quantity: "))
if quantity >= 10:
    print("Car")
else:
    print("Bike")
"""


SHIP = """paid = input("Paid (yes/no): ") == "yes"
regular = input("Regular (yes/no): ") == "yes"
if paid or regular:
    print("Send it")
else:
    print("Wait")
if regular and not paid:
    print("Add to the bill")
"""

# Line 3 is wrong on purpose. Page 5-P26 repairs it.
DELIVERY = """total = float(input("Total: "))
pickup = input("Pickup (yes/no): ") == "yes"
if pickup or total > 500:
    print("Delivery : 0")
elif total >= 200:

    print("Delivery : 30")
else:
    print("Delivery : 50")
"""

BIG_ORDERS = """big = 0
biggest = 0
while True:
    text = input()
    if not text:
        break
    quantity = int(text)
    if quantity >= 10:
        big += 1
    if quantity > biggest:
        biggest = quantity

print(f"Big orders : {big}")
print(f"Biggest : {biggest}")
"""

project = {"scripts/size.py": SIZE, "scripts/ship.py": SHIP, "scripts/delivery.py": DELIVERY, "scripts/big_orders.py": BIG_ORDERS}

if not (PROJECT / "scripts").is_dir():
    print("STOPPED: there is no shop-tools/scripts here. Run start_practice.py first.")
    sys.exit(1)

if len(sys.argv) > 1:
    wanted = [f"scripts/{name.removesuffix('.py')}.py" for name in sys.argv[1:]]
    if not set(wanted) <= set(project):
        print("STOPPED: the names are size, ship, delivery and big_orders. Nothing was changed.")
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
