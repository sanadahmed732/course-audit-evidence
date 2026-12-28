#!/usr/bin/env python3
"""Off-camera readiness check before a lecture-13 take.

usage: python ../camera_tests.py 1     (from parcel-tests, before part one)
       python ../camera_tests.py 2     (from parcel-tests, before part two)

It prints "Ready to record" only when the folders are in the state the pages
expect. Anything else prints NOT READY with the reason, so a take never starts
on the wrong state.
"""
import os
import subprocess
import sys


def read(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except OSError:
        return ""


def count_tests(project):
    result = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "--tb=no"],
                            cwd=project, capture_output=True, text=True)
    return sum(1 for line in result.stdout.splitlines() if "::" in line)


def fail(reason):
    print("NOT READY: " + reason)
    raise SystemExit(1)


def part_one(parcel, shop):
    if not os.path.isdir(shop):
        fail("shop-tests is missing")
    if os.path.isdir(os.path.join(shop, "tests")) and os.listdir(os.path.join(shop, "tests")):
        fail("shop-tests already has tests")
    tests = count_tests(parcel)
    if tests != 8:
        fail("parcel-tests collects {} tests, not 8".format(tests))
    weight = read(os.path.join(parcel, "src", "parcel", "weight.py"))
    if "return int(number) * 1000" not in weight:
        fail("weight.py is not the version with the mistake in it")
    if "2.5" in read(os.path.join(parcel, "tests", "test_weight.py")):
        fail("test_weight.py already has the 2.5 kg row")


def part_two(parcel, shop):
    if count_tests(shop) != 10:
        fail("shop-tests collects {} tests, not 10".format(count_tests(shop)))
    if not os.path.isfile(os.path.join(shop, "data", "prices.csv")):
        fail("data/prices.csv is missing")
    rows = [line for line in read(os.path.join(shop, "data", "prices.csv")).splitlines() if line.strip()]
    if len(rows) != 4:
        fail("data/prices.csv has {} lines, not 4".format(len(rows)))
    for name in ("table.py", "money.py", "rates.py"):
        if not os.path.isfile(os.path.join(shop, "src", "shop_convert", name)):
            fail("src/shop_convert/{} is missing".format(name))
    if os.path.isfile(os.path.join(shop, "tests", "test_table.py")):
        fail("tests/test_table.py already exists")
    cost_test = read(os.path.join(parcel, "tests", "test_cost.py"))
    if not cost_test:
        fail("tests/test_cost.py is missing")
    if 'patch("parcel.rates.fetch_price"' not in cost_test:
        fail("test_cost.py is not the first attempt (the patch is already right)")
    if "assert_called_once_with" in cost_test:
        fail("test_cost.py already asks about the city")
    if "return round(number * 1000)" not in read(os.path.join(parcel, "src", "parcel", "weight.py")):
        fail("part one of the exercise is not finished in weight.py")


def main():
    part = sys.argv[1] if len(sys.argv) > 1 else "1"
    parcel = os.getcwd()
    shop = os.path.join(os.path.dirname(parcel), "shop-tests")
    if part == "1":
        part_one(parcel, shop)
    else:
        part_two(parcel, shop)
    print("Ready to record")


if __name__ == "__main__":
    main()
