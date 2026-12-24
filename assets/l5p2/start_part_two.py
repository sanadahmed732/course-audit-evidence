# Puts the files lecture five, part two needs before a take, in place. Copy it to /c/course/05 and run it there:
#   python start_part_two.py              delivery.py, big_orders.py and the checker. If one is already there, it stops and changes nothing
#   python start_part_two.py delivery     only that one, new again, over the old one
#   python start_part_two.py big_orders   only that one
#   python start_part_two.py check        only the checker
# start_practice.py of part one has to run before it. Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE / "shop-tools"

# Line 3 has no equals sign on purpose. Page 5-P26 repairs it.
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

CHECK = '''"""Checks the two files part two asks you to write. Run it from shop-tools: python ../check_part_two.py"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE / "shop-tools" / "scripts"
QUANTITIES = HERE / "shop-tools" / "data" / "quantities.txt"


def run(path, typed):
    done = subprocess.run([sys.executable, str(path)], input=typed,
                          capture_output=True, text=True, timeout=20)
    return done.stdout.strip()


def row(status, name):
    print("%-9s%s" % (status, name))


def detail(label, value):
    print("%9s%-9s: %s" % ("", label, value))


failed = []

if sys.version_info[:2] == (3, 14):
    row("OK", "%-16s%s" % ("Python 3.14", "%d.%d.%d" % sys.version_info[:3]))
else:
    row("WRONG", "%-16s%s" % ("Python 3.14", "%d.%d.%d" % sys.version_info[:3]))
    failed.append("Python 3.14")

delivery = SCRIPTS / "delivery.py"
if not delivery.exists():
    row("MISSING", "delivery.py")
    failed.append("delivery.py")
else:
    typed = "500, no"
    expected = "Delivery : 0"
    out = run(delivery, "500\\nno\\n")
    found = re.findall(r"Delivery : \\d+", out)
    got = found[-1] if found else out
    if got == expected:
        row("OK", "delivery.py")
    else:
        row("WRONG", "delivery.py")
        detail("Typed", typed)
        detail("Expected", expected)
        detail("Yours", got.replace("\\n", " / "))
        failed.append("delivery.py")

big = SCRIPTS / "big_orders.py"
if not big.exists():
    row("MISSING", "big_orders.py")
    failed.append("big_orders.py")
else:
    numbers = QUANTITIES.read_text(encoding="ascii").strip()
    expected = "Big orders : 5\\nBiggest : 19"
    got = run(big, numbers + "\\n\\n")
    if got == expected:
        row("OK", "big_orders.py")
    else:
        row("WRONG", "big_orders.py")
        detail("Typed", "data/quantities.txt")
        detail("Expected", expected.replace("\\n", " / "))
        detail("Yours", got.replace("\\n", " / "))
        failed.append("big_orders.py")

if failed:
    print("NOT READY: " + ", ".join(failed))
    sys.exit(1)
print("READY")
'''

project = {"scripts/delivery.py": DELIVERY, "scripts/big_orders.py": BIG_ORDERS, "check_part_two.py": CHECK}
short = {"delivery": "scripts/delivery.py", "big_orders": "scripts/big_orders.py", "check": "check_part_two.py"}

if not (PROJECT / "scripts").is_dir():
    print("STOPPED: there is no shop-tools/scripts here. Run start_practice.py first.")
    sys.exit(1)

if len(sys.argv) > 1:
    if not set(sys.argv[1:]) <= set(short):
        print("STOPPED: the names are delivery, big_orders and check. Nothing was changed.")
        sys.exit(1)
    wanted = [short[name] for name in sys.argv[1:]]
else:
    wanted = list(project)
    already = [name for name in wanted
               if (HERE / name if name == "check_part_two.py" else PROJECT / name).exists()]
    if already:
        print("STOPPED: already here: " + ", ".join(already) + ". Nothing was changed.")
        sys.exit(1)

for name in wanted:
    target = HERE / name if name == "check_part_two.py" else PROJECT / name
    target.write_text(project[name], encoding="ascii", newline="\n")
    print("Made  : " + name)
