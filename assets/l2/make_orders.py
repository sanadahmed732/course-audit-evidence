# Makes one practice order file for every day of 2014.
# The files are the same on every computer. Screen output is ASCII only.
from datetime import date, timedelta
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
INBOX = PROJECT / "inbox"
BUSY_DAY = date(2014, 11, 28)

state = 1595


def pick(low, high):
    """Return the next number from low to high, always in the same order."""
    global state
    state = (state * 1103515245 + 12345) % 2147483648
    return low + (state >> 16) % (high - low + 1)


INBOX.mkdir(exist_ok=True)
order_number = 100000
files = 0
rows = 0
day = date(2014, 1, 1)

while day.year == 2014:
    busy = day == BUSY_DAY
    lines = ["Order ID,Order Date,Quantity,Status"]
    for _ in range(42 if busy else pick(10, 18)):
        order_number += pick(1, 9)
        quantity = pick(1, 20)
        cancelled = pick(1, 100) <= (45 if busy else 9)

        status = "Cancelled" if cancelled else "Paid"
        lines.append(f"CA-2014-{order_number},{day},{quantity},{status}")
    path = INBOX / f"orders_{day}.csv"
    path.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    files += 1
    rows += len(lines) - 1
    day += timedelta(days=1)

print(f"Files made : {files}")
print(f"Orders     : {rows}")
print("Folder     : inbox")
