"""Lecture 41 part one checker. Run inside lecture-41:

    python ../check_lecture_41.py

0 of 6 is the expected result before you type anything.
"""
import hashlib
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import objects
except ModuleNotFoundError:
    sys.exit("objects.py was not found. Run this inside lecture-41.")


class FakeStore:
    # Remembers the calls, so the checker can look at them.
    def __init__(self, broken_copy=False):
        self.items, self.broken, self.calls = {}, broken_copy, []

    def put(self, bucket, key, data, only_if_new=False, **_):
        self.calls.append("put")
        if only_if_new and key in self.items:
            return False
        self.items[key] = data
        return True

    def head(self, bucket, key):
        return {"sha256": hashlib.sha256(self.items[key]).hexdigest()}

    def copy(self, bucket, old, new):
        self.calls.append("copy")
        self.items[new] = b"half" if self.broken else self.items[old]

    def delete(self, bucket, key):
        self.calls.append("delete")
        del self.items[key]


def uri():
    assert objects.split_uri("s3://lake/raw/a/b.json") == \
        ("lake", "raw/a/b.json"), "only the first slash ends the bucket name"
    assert objects.split_uri("s3://lake/") == ("lake", ""), \
        "an empty key is allowed"


def key_name():
    key = objects.raw_key("crm", "clients", "2026-01-09", "x.json")
    assert key == "raw/crm/clients/ingest_date=2026-01-09/x.json", \
        "expected raw/source/table/ingest_date=day/name"


def once():
    store = FakeStore()
    assert objects.put_once(store, "b", "k", b"first") is True, \
        "a new key must be created"
    assert objects.put_once(store, "b", "k", b"second") is False, \
        "say False when the key is taken"
    assert store.items["k"] == b"first", "the first object was overwritten"


def fingerprint():
    facts = {"sha256": hashlib.sha256(b"abc").hexdigest(), "size": 3}
    assert objects.same_bytes(b"abc", facts) is True, "these are equal"
    assert objects.same_bytes(b"abd", facts) is False, \
        "same size, different bytes"


def looks_like():
    keys = ["raw/a/1", "raw/b/x/2", "raw/a/3", "raw/file", "other/c/4"]
    assert objects.folders(keys, "raw/") == ["a", "b"], \
        "expected a and b once each, without the file and without other/"
    assert objects.folders(keys, "") == ["other", "raw"], \
        "an empty prefix means the whole bucket, sorted"


def moving():
    store = FakeStore()
    store.items["old"] = b"data"
    assert objects.move(store, "b", "old", "new") is True, "the move failed"
    assert store.items == {"new": b"data"}, "expected only the new key"
    broken = FakeStore(broken_copy=True)
    broken.items["old"] = b"data"
    assert objects.move(broken, "b", "old", "new") is False, \
        "a bad copy must return False"
    assert broken.items["old"] == b"data", \
        "the old object was deleted after a bad copy"


CHECKS = [("split uri", uri), ("raw key", key_name), ("write once", once),
          ("same bytes", fingerprint), ("folders", looks_like),
          ("safe move", moving)]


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
