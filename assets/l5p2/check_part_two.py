"""Checks the two files part two asks you to write. Run it from shop-tools: python ../check_part_two.py"""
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
