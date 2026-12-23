# Makes the practice project for lecture five. All data is made up (seed 2027).
# Screen output is ASCII only.
import random
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-tools"
PRODUCTS = 5


def make_quantities():
    """The quantities of the same 12 orders as in lectures three and four."""
    numbers = random.Random(2027)
    quantities = []
    for _ in range(12):
        int(numbers.random() * PRODUCTS)  # the product, not needed here
        quantities.append(1 + int(numbers.random() * 20))
        numbers.random()  # paid or not, not needed here
    return quantities


if PROJECT.exists():
    print("STOPPED: shop-tools is already here. Nothing was changed.")
    sys.exit(1)

(PROJECT / "data").mkdir(parents=True)
(PROJECT / "scripts").mkdir()

# One quantity on each line, then one empty line that means the end.
lines = [str(quantity) for quantity in make_quantities()] + ["", ""]
(PROJECT / "data" / "quantities.txt").write_text(
    "\n".join(lines), encoding="ascii", newline="\n"

)

print("Made : shop-tools")
print("Data : made up, seed 2027")
print("Your turn : scripts is empty")