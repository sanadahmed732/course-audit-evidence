"""Lecture 43 part two checker. Run inside lecture-43:

    python ../check_lecture_43_part_two.py

0 of 6 is the expected result before you type anything.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import stream
except ModuleNotFoundError:
    sys.exit("stream.py was not found. Run this inside lecture-43.")


def polling():
    log = list("abcdef")
    assert stream.poll(log, 2, 3) == ["c", "d", "e"], \
        "start at the offset, and respect the limit"
    assert stream.poll(log, 5, 3) == ["f"], "the last batch can be short"
    assert stream.poll(log, 6, 3) == [], "at the end there is nothing to read"


def order():
    calls = []
    stream.handle(["x", "y"], 10, lambda batch: calls.append(("work", batch)),
                  lambda offset: calls.append(("commit", offset)))
    assert calls, "nothing was called"
    assert calls == [("work", ["x", "y"]), ("commit", 12)], \
        "expected the work first, then a commit at 12"


def again():
    batch = [{"event_id": "a"}, {"event_id": "b"}, {"event_id": "c"}]
    assert stream.fresh_only(batch, {"b", "z"}) == [batch[0], batch[2]], \
        "expected a and c, whole events and in order"
    assert stream.fresh_only(batch, {"a", "b", "c"}) == [], \
        "all of them were seen"


def window():
    found = [stream.window_start(minute, 10) for minute in (600, 609, 610)]
    assert found == [600, 600, 610], "609 belongs to 600, and 610 starts new"
    assert stream.window_start(47, 15) == 45, "use the size that you get"


def closing():
    assert stream.closed_windows([600, 610, 620], 625, 5, 10) == \
        [600, 610], "waiting until 620 closes 600 and 610"
    assert stream.closed_windows([600], 614, 5, 10) == [], \
        "609 can still arrive, do not close yet"
    assert stream.closed_windows([600], 610, 0, 10) == [600], \
        "without waiting, 610 closes the window 600"


def sharing():
    for members in (1, 2, 3, 5):
        shares = [stream.assign([0, 1, 2, 3], members, index)
                  for index in range(members)]
        assert None not in shares, "nothing was returned"
        assert sorted(sum(shares, [])) == [0, 1, 2, 3], \
            "every partition needs one reader, and only one"
        assert max(map(len, shares)) - min(map(len, shares)) <= 1, \
            "share the partitions fairly"


CHECKS = [("poll", polling), ("commit order", order), ("no duplicates", again),
          ("window", window), ("closing", closing), ("group", sharing)]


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
