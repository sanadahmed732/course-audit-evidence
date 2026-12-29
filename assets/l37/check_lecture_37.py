"""Lecture 37 part one checker. Run inside lecture-37:

    python ../check_lecture_37.py

0 of 6 is the expected result before you type anything.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
try:
    import quality
except ModuleNotFoundError:
    sys.exit("quality.py was not found. Run this inside lecture-37.")

GOOD = {"order_id": "T-1", "customer_id": "K-1", "order_date": "2026-05-01",
        "quantity": "2", "unit_price": "10.00", "amount": "20.00",
        "status": "paid", "updated_at": "2026-05-01T09:00:00"}


def row(**changes):
    return {**GOOD, **changes}


def schema_gate():
    names = list(GOOD)
    assert quality.check_schema(names[1:]) == ["order_id"], \
        "a missing column was not reported"
    assert quality.check_schema(names + ["note"]) == [], \
        "an extra column must not be reported as missing"


def completeness():
    assert quality.check_required(row(customer_id="  ")) == \
        ["missing_customer_id"], "a value made of spaces is still empty"
    assert len(quality.check_required(row(order_id="", order_date=""))) == 2, \
        "report every empty value, not only the first"
    assert quality.check_required(row()) == [], "a good row was rejected"


def validity():
    for value in ["0", "-1", "two", ""]:
        assert quality.check_quantity(row(quantity=value)) == \
            ["invalid_quantity"], f"quantity {value!r} was accepted"
    assert quality.check_quantity(row(quantity="1")) == [], \
        "quantity 1 is valid"


def uniqueness():
    rows = [row(), row(order_id="T-2"), row(status="new"),
            row(order_id=""), row(order_id="")]
    assert quality.find_duplicates(rows) == {"T-1"}, \
        "expected only T-1 (empty ids belong to the completeness check)"


def reference():
    assert quality.check_customer(row(), {"K-2"}) == ["unknown_customer"], \
        "an unknown customer was accepted"
    assert quality.check_customer(row(), {"K-1"}) == [], \
        "a known customer was rejected"
    assert quality.check_customer(row(customer_id=""), {"K-1"}) == [], \
        "an empty id belongs to the completeness check"


def gate():
    assert quality.decide(100, 6) == "STOP", "6 percent must stop the file"
    assert quality.decide(0, 0) == "STOP", "an empty file must stop"
    assert quality.decide(100, 5) == "LOAD", "exactly 5 percent is allowed"


CHECKS = [("schema gate", schema_gate), ("completeness", completeness),
          ("validity", validity), ("uniqueness", uniqueness),
          ("referential integrity", reference), ("quality gate", gate)]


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
