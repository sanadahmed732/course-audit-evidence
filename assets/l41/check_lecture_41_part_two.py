"""Lecture 41 part two checker. Run inside lecture-41:

    python ../check_lecture_41_part_two.py

0 of 6 is the expected result before you type anything.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import zones
except ModuleNotFoundError:
    sys.exit("zones.py was not found. Run this inside lecture-41.")


def access():
    rules = [{"actions": ["get"], "prefix": "a/"},
             {"actions": ["put"], "prefix": "b/"}]
    assert zones.is_allowed(rules, "get", "a/1") is True, "rule one allows it"
    assert zones.is_allowed(rules, "put", "a/1") is False, \
        "action and prefix must match in the same rule"
    assert zones.is_allowed(rules, "get", "x/a/1") is False, \
        "the key must start with the prefix"
    assert zones.is_allowed([], "get", "a/1") is False, \
        "no rules means refused"


def complete():
    keys = ["t/ingest_date=02/_SUCCESS", "t/ingest_date=02/p1",
            "t/ingest_date=01/_SUCCESS", "t/ingest_date=03/p1",
            "x/ingest_date=09/_SUCCESS", "t/ingest_date=04/not_SUCCESS"]
    assert zones.ready_days(keys, "t/") == ["01", "02"], \
        "expected 01 and 02: sorted, this table only, marker present"


def pointer():
    calls = []

    class Store:
        @staticmethod
        def put(bucket, key, data, **options):
            calls.append((bucket, key, json.loads(data), options))
            return True

    zones.publish(Store, "b", "now.json", ["v2/a", "v2/b"])
    assert calls, "nothing was written"
    assert calls == [("b", "now.json", {"files": ["v2/a", "v2/b"]}, {})], \
        "expected one put, with the list under files, that may overwrite"


def swamp():
    assert zones.undescribed({"b", "a", "c"}, {"c": {}, "z": {}}) == \
        ["a", "b"], "expected a and b, sorted"
    assert zones.undescribed({"c"}, {"c": {}}) == [], "c is described"


def expiry():
    items = [{"key": "v/1", "age_days": 31}, {"key": "v/2", "age_days": 90},
             {"key": "v/3", "age_days": 30}, {"key": "raw/1", "age_days": 99}]
    rule = {"prefix": "v/", "days": 30}
    assert zones.expired_keys(items, rule, []) == ["v/1", "v/2"], \
        "older than 30 days, and only under the prefix"
    assert zones.expired_keys(items, rule, ["v/2"]) == ["v/1"], \
        "a key that readers use now must stay, however old it is"


def cost():
    price = {"gb_month": 2, "per_1000_reads": 5}
    assert zones.monthly_cost(10, 3000, price) == (20, 15), \
        "expected storage 20 and requests 15"


CHECKS = [("access", access), ("ready days", complete),
          ("publish", pointer), ("undescribed", swamp),
          ("expiry", expiry), ("cost", cost)]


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
