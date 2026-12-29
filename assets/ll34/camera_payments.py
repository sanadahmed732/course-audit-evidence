# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-payments, with one mistake that is there on purpose, and commits them.
#   python ../camera_payments.py 1   for cue 17
#   python ../camera_payments.py 2   for cue 34-P16
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-payments"

files = {
    "1": {
        "transfers.py": r'''# Moves the transfers of the banks from the source to the target: python transfers.py
from sqlalchemy import text

READ = text("SELECT transfer_id, sent_at, bank, amount, note FROM app.transfers ORDER BY transfer_id")
WRITE = text("INSERT INTO house.transfers VALUES (:transfer_id, :sent_at, :bank, :amount, :note)")


def move(source, target):
    """Read from the first engine, write with the second one. It gives back how many rows it moved."""
    with source.connect() as reading:
        found = reading.execute(READ).mappings()
        rows = [dict(row) for row in found.fetchmany(1000)]
    with target.connect() as writing:
        writing.execute(WRITE, rows)
        writing.commit()
    return len(rows)


if __name__ == "__main__":
    from engines import source, target
    print("moved", move(source, target))
''',
    },
    "2": {
        "transfers.py": r'''# Moves the transfers of the banks from the source to the target: python transfers.py
from sqlalchemy import text

READ = text("SELECT transfer_id, sent_at, bank, amount, note FROM app.transfers ORDER BY transfer_id")
WRITE = text("INSERT INTO house.transfers VALUES (:transfer_id, :sent_at, :bank, :amount, :note)")
EMPTY = text("TRUNCATE house.transfers")


def move(source, target):
    """Read from the first engine, write with the second one. It gives back how many rows it moved."""
    moved = 0
    with source.connect() as reading:
        result = reading.execute(READ, execution_options={"yield_per": 1000})
        with target.begin() as writing:
            writing.execute(EMPTY)
            for batch in result.mappings().partitions(1000):
                rows = [dict(row) for row in batch]
                writing.execute(WRITE, rows)
                moved += len(rows)
    return moved


if __name__ == "__main__":
    from engines import source, target
    print("moved", move(source, target))
''',
        "test_transfers.py": r'''# Tests transfers.py on a real database that is made for the test: python -m pytest test_transfers.py
from datetime import datetime
from decimal import Decimal

from sqlalchemy import text

from transfers import move

ROWS = [
    (1, datetime(2031, 1, 5, 9, 30), "Hill Bank", Decimal("900.25"), "didn't sign"),
    (2, datetime(2031, 1, 5, 23, 59), "Sea Bank", Decimal("40.00"), None),
    (7, datetime(2031, 1, 6, 0, 0), "Hill Bank", Decimal("0.50"), "ok"),
]


def fill(place):
    names = ("transfer_id", "sent_at", "bank", "amount", "note")
    write = text("INSERT INTO app.transfers VALUES (:transfer_id, :sent_at, :bank, :amount, :note)")
    with place.begin() as connection:
        connection.execute(write, [dict(zip(names, row)) for row in ROWS])


def read(place):
    with place.connect() as connection:
        return [tuple(row) for row in connection.execute(text("SELECT * FROM house.transfers ORDER BY transfer_id"))]


def test_every_column_arrives(place):
    fill(place)
    assert move(place, place) == 3
    assert len(read(place)) == 3


def test_second_night(place):
    fill(place)
    move(place, place)
    move(place, place)
    assert len(read(place)) == 3
''',
    },
}
messages = {"1": "Move the transfers of the banks", "2": "Move the transfers each night and test it"}


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)


if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-payments here.")
    sys.exit(1)
git("add", ".")
git("commit", "--allow-empty", "-m", "Keep the work of the lecture")
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
