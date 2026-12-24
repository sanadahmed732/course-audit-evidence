"""Checks that the orders API and the saved answer are in the state the lecture expects."""
import json
import os
import subprocess
import sys
import urllib.request

BASE = "http://localhost:8000"
COL = 9


def line(status, name, detail=""):
    print(("%-*s%s%s" % (COL, status, name, detail)).rstrip())


def python_ok():
    v = sys.version_info
    line("OK", "Python %d.%d" % (v.major, v.minor), "     %d.%d.%d" % (v.major, v.minor, v.micro))
    return True


def api_ok():
    try:
        with urllib.request.urlopen(BASE + "/orders/1003", timeout=5) as r:
            code = r.status
    except Exception:
        line("WRONG", "API answers", "     not answering on port 8000")
        return False
    line("OK" if code == 200 else "WRONG", "API answers", "     %d" % code)
    return code == 200


def saved_answer_ok():
    path = os.path.join("logs", "order_1007.txt")
    if not os.path.exists(path):
        line("WRONG", "Saved answer", "     logs/order_1007.txt is missing")
        return False
    text = open(path, encoding="utf-8", errors="replace").read()
    ok = True
    for label, needle in (("Saved status", "HTTP/1.1 200 OK"),
                          ("Saved headers", "Content-Type: application/json"),
                          ("Saved order", '"order_id": 1007')):
        good = needle in text
        line("OK" if good else "WRONG", label)
        ok = ok and good
    return ok


def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)


def script_ok(script, args, expect_no_file=None, expect_file=None):
    if not os.path.exists(os.path.join("scripts", script)):
        line("WRONG", script, "     scripts/%s is missing" % script)
        return False, ""
    if expect_no_file and os.path.exists(expect_no_file):
        os.remove(expect_no_file)
    r = run("bash scripts/%s %s" % (script, args))
    code = r.returncode
    if expect_no_file:
        exists = os.path.exists(expect_no_file)
        if code == 0 or exists:
            found = "%d, and a file with %s" % (code, open(expect_no_file).read().strip()
                                               if exists else "nothing")
            return False, found
        return True, ""
    if expect_file:
        if code != 0 or not os.path.exists(expect_file):
            return False, "exit code %d, and no %s" % (code, expect_file)
        try:
            data = json.load(open(expect_file, encoding="utf-8"))
        except ValueError:
            return False, "%s is not JSON" % expect_file
        if len(data) != 12:
            return False, "%s has %d orders, not 12" % (expect_file, len(data))
        return True, ""
    return code == 0, "exit code %d" % code


def main():
    part_two = "--part" in sys.argv and "2" in sys.argv
    ok = python_ok()
    ok = api_ok() and ok
    if not part_two:
        ok = saved_answer_ok() and ok
        print("READY" if ok else "NOT READY")
        return 0 if ok else 1

    bad = []
    good, found = script_ok("get_order.sh", "9999", expect_no_file="data/order_9999.json")
    if good:
        line("OK", "get_order.sh")
    else:
        line("WRONG", "get_order.sh")
        print("         Ran      : bash scripts/get_order.sh 9999")
        print("         Expected : an exit code that is not 0, and no file")
        print("         Found    : %s" % found)
        bad.append("get_order.sh")
    good, found = script_ok("get_all.sh", "", expect_file="data/orders.json")
    if good:
        line("OK", "get_all.sh")
    else:
        line("WRONG", "get_all.sh")
        print("         Ran      : bash scripts/get_all.sh")
        print("         Expected : an exit code of 0, and data/orders.json with 12 orders")
        print("         Found    : %s" % found)
        bad.append("get_all.sh")
    if bad:
        print("NOT READY: %s" % ", ".join(bad))
        return 1
    print("READY")
    return 0


if __name__ == "__main__":
    sys.exit(main())
