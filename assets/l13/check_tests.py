#!/usr/bin/env python3
"""Review a learner's tests for lecture 13.

usage: python ../check_tests.py --part 1
       python ../check_tests.py --part 2

Run from inside the project folder. It never edits the learner's tests: the
broken copies of the code are swapped in for one run each and put back.

Part one checks the tests for to_grams (parcel-tests).
Part two checks the tests for ship_cost (parcel-tests) and that they stay off
the network.
"""
import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile

OK = "OK"
WRONG = "WRONG"
ORDER = []


def say(status, text):
    print("{:<8} {}".format(status, text))
    ORDER.append((status, text))


def detail(text):
    print("         " + text)


def note(text):
    print("         " + text)


def py_exe():
    return sys.executable


def run_pytest(project, extra=(), env_extra=None, guard_log=None):
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([p for p in (env.get("PYTHONPATH", ""), guard_log and os.path.dirname(guard_log) or "") if p])
    if env_extra:
        env.update(env_extra)
    args = [py_exe(), "-m", "pytest", "-q", "--tb=no", "-p", "no:cacheprovider"]
    args.extend(extra)
    result = subprocess.run(args, cwd=project, env=env, capture_output=True, text=True)
    return result


def netguard_plugin(folder):
    plugin = os.path.join(folder, "netguard.py")
    with open(plugin, "w", encoding="utf-8") as handle:
        handle.write(
            "import json, os, socket\n"
            "LOG = os.environ['NETGUARD_LOG']\n"
            "current = {'nodeid': ''}\n"
            "\n"
            "def pytest_runtest_setup(item):\n"
            "    current['nodeid'] = item.nodeid\n"
            "\n"
            "def _record(address):\n"
            "    with open(LOG, 'a', encoding='utf-8') as handle:\n"
            "        handle.write(json.dumps({'nodeid': current['nodeid'], 'address': str(address)}) + '\\n')\n"
            "\n"
            "def _refuse(*args, **kwargs):\n"
            "    address = args[1] if len(args) > 1 else (args[0] if args else '')\n"
            "    _record(address)\n"
            "    raise OSError(101, 'Network is unreachable')\n"
            "\n"
            "def pytest_configure(config):\n"
            "    socket.socket.connect = _refuse\n"
            "    socket.create_connection = _refuse\n"
        )
    return plugin


def tests_green(project):
    result = run_pytest(project)
    return result.returncode == 0, result


def collected(project):
    result = subprocess.run(
        [py_exe(), "-m", "pytest", "--collect-only", "-q", "--tb=no", "-p", "no:cacheprovider"],
        cwd=project, capture_output=True, text=True)
    count = 0
    for line in result.stdout.splitlines():
        line = line.strip()
        if "::" in line:
            count += 1
    return count


def read(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except OSError:
        return ""


def broken_run(project, rel, content):
    """swap a file for one run, then put the learner's file back"""
    path = os.path.join(project, rel)
    original = read(path)
    try:
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
        result = run_pytest(project)
    finally:
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(original)
    return result


def verdict():
    """(ready, name of the first check that came back wrong)"""
    for status, name in ORDER:
        if status == WRONG:
            return False, name
    return True, ""


def part_one(project):
    say(OK, "Python {}.{}      {}".format(sys.version_info[0], sys.version_info[1],
                                          "{}.{}.{}".format(*sys.version_info[:3])))

    green, result = tests_green(project)
    if not green:
        say(WRONG, "your tests")
        note("They do not pass on the code as it is. Fix that first.")
        detail("python -m pytest -q")
        return
    say(OK, "your tests")

    test_file = os.path.join(project, "tests", "test_weight.py")
    text = read(test_file)
    count = collected(project)
    if count >= 8 and "pytest.raises" in text and "parametrize" in text:
        say(OK, "rows")
    else:
        say(WRONG, "rows")
        note("The two tables are not there: {} tests, raises={}".format(count, "pytest.raises" in text))
        return

    broken = WEIGHT_TRUNCATED
    result = broken_run(project, "src/parcel/weight.py", broken)
    if result.returncode == 0:
        say(WRONG, "broken copies")
        note("Your tests stay green on a broken copy of the code")
        note("There, 2.5 kg gives 2000")
        say(OK, "your code")
        return
    say(OK, "broken copies")

    code = os.path.join(project, "src", "parcel", "weight.py")
    probe = subprocess.run(
        [py_exe(), "-c",
         "from parcel.weight import to_grams\n"
         "assert to_grams('2 kg') == 2000, to_grams('2 kg')\n"
         "try:\n"
         "    to_grams('heavy')\n"
         "except ValueError:\n"
         "    pass\n"
         "else:\n"
         "    raise SystemExit('no ValueError')\n"],
        cwd=project, capture_output=True, text=True)
    if probe.returncode == 0:
        say(OK, "your code")
    else:
        say(WRONG, "your code")
        note("The function does not do what the task says")
        return


def part_two(project):
    say(OK, "Python {}.{}      {}".format(sys.version_info[0], sys.version_info[1],
                                          "{}.{}.{}".format(*sys.version_info[:3])))

    folder = tempfile.mkdtemp(prefix="l13guard-")
    guard_log = os.path.join(folder, "attempts.jsonl")
    netguard_plugin(folder)
    open(guard_log, "w").close()
    env = dict(os.environ)
    env["NETGUARD_LOG"] = guard_log
    env["PYTHONPATH"] = os.pathsep.join([folder, env.get("PYTHONPATH", "")])
    args = [py_exe(), "-m", "pytest", "-q", "--tb=no", "-p", "netguard", "-p", "no:cacheprovider"]
    subprocess.run(args, cwd=project, env=env, capture_output=True, text=True)
    attempts = [json.loads(line) for line in read(guard_log).splitlines() if line.strip()]
    if attempts:
        say(WRONG, "off the network")
        first = attempts[0]["nodeid"] or "your tests"
        note("Tried to go out : " + first)
        note("Which name does the code call? Patch that one")
        return
    say(OK, "off the network")

    green, result = tests_green(project)
    if not green:
        say(WRONG, "your tests")
        note("They do not pass on the code as it is.")
        return
    say(OK, "your tests")

    result = broken_run(project, "src/parcel/cost.py", COST_OTHER_CITY)
    if result.returncode == 0:
        say(WRONG, "broken copies")
        note("Your tests stay green on a broken copy of the code")
        note("There, the source is asked about another city")
        say(OK, "your code")
        return
    say(OK, "broken copies")

    probe = subprocess.run(
        [py_exe(), "-c",
         "import os\n"
         "os.environ['NO_NETWORK_PROBE'] = '1'\n"
         "from parcel.cost import ship_cost\n"
         "print('import ok')\n"],
        cwd=project, capture_output=True, text=True)
    if probe.returncode == 0:
        say(OK, "your code")
    else:
        say(WRONG, "your code")
        note("ship_cost does not import")
        return


WEIGHT_TRUNCATED = '''def to_grams(text):
    number = text.lower().replace("kg", "").strip()
    if not number:
        raise ValueError(f"Not a weight: {text}")
    number = float(number)
    if number < 0:
        raise ValueError(f"Not a weight: {text}")
    if number < 10:
        # light parcels are counted in whole kilos
        return int(number) * 1000
    return int(number * 1000)
'''

COST_OTHER_CITY = '''from parcel.weight import to_grams
from parcel.rates import fetch_price


def ship_cost(weight_text, city):
    grams = to_grams(weight_text)
    price = fetch_price("Cairo")
    return grams / 1000 * price
'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--part", default="1", choices=["1", "2"])
    args = parser.parse_args()
    project = os.getcwd()
    if args.part == "1":
        part_one(project)
    else:
        part_two(project)
    ready, name = verdict()
    if ready:
        print("READY.")
    else:
        print("NOT READY: " + name + ".")


if __name__ == "__main__":
    main()
