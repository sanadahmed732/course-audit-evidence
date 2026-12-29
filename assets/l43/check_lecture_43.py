"""Lecture 43 part one checker. Run inside lecture-43:

    python ../check_lecture_43.py

0 of 6 is the expected result before you type anything.
"""
import os
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import workers
except ModuleNotFoundError:
    sys.exit("workers.py was not found. Run this inside lecture-43.")


def cut():
    chunks = workers.split(list("abcdefg"), 3)
    assert chunks is not None, "nothing was cut"
    assert sorted("".join(sum(chunks, []))) == list("abcdefg"), \
        "every row must be in exactly one chunk"
    assert sorted(map(len, chunks)) == [2, 2, 3], \
        "the chunks must be equal, or differ by one row"


def small_result():
    partial = {}
    for city, cents in (("A", 100), ("B", 50), ("A", 25)):
        workers.add_order(partial, {"city": city, "cents": cents})
    assert partial, "nothing was added"
    assert {city: tuple(value) for city, value in partial.items()} == \
        {"A": (125, 2), "B": (50, 1)}, "expected (cents, orders) for each city"


def together():
    final = {}
    workers.merge(final, {"A": (100, 1)})
    workers.merge(final, {"A": (900, 9), "B": (5, 1)})
    assert final, "nothing was merged"
    assert {city: tuple(value) for city, value in final.items()} == \
        {"A": (1000, 10), "B": (5, 1)}, "add sums to sums, counts to counts"


def stable():
    keys = [f"K-{n}" for n in range(200)]
    found = [workers.partition_of(key, 4) for key in keys]
    assert None not in found, "nothing was returned"
    assert set(found) == {0, 1, 2, 3}, "expected the numbers 0 to 3"
    code = ("import sys; sys.path.insert(0, '.'); import workers; "
            "print([workers.partition_of(f'K-{n}', 4) for n in range(200)])")
    other = subprocess.run([sys.executable, "-B", "-c", code],
                           env={**os.environ, "PYTHONHASHSEED": "7"},
                           capture_output=True, text=True).stdout
    assert other.strip() == str(found), \
        "another process gave another answer, do not use hash()"


def salting():
    pieces = {workers.salt_key("big", n, {"big"}, 3) for n in range(9)}
    assert None not in pieces, "nothing was returned"
    assert len(pieces) == 3, "a heavy key must become exactly 3 keys"
    assert all(piece.startswith("big") for piece in pieces), \
        "keep the old name at the start, to join the pieces later"
    assert workers.salt_key("small", 5, {"big"}, 3) == "small", \
        "a light key must stay as it is"


def lost():
    assert workers.lost_tasks([0, 1, 2, 3], {0: {}, 3: {}}) == [1, 2], \
        "expected 1 and 2, an empty result is still a result"
    assert workers.lost_tasks([0], {0: {"A": 1}}) == [], "nothing was lost"


CHECKS = [("split", cut), ("map", small_result), ("reduce", together),
          ("partition", stable), ("salt", salting), ("lost tasks", lost)]


def main():
    passed = 0
    for name, check in CHECKS:
        try:
            check()
        except Exception as error:
            print(f"FAIL - {name} ({ascii(str(error))[1:-1]})")
        else:
            passed += 1
            print(f"PASS - {name}")
    print(f"{passed} of {len(CHECKS)} passed")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
