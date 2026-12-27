# Checks the exercise of part two of lecture nine. Run it from inside order-loader.
# It runs load_orders.py five times, each with a different day, and reads what came out.
# Screen output is ASCII only.
import os
import platform
import subprocess
import sys
from pathlib import Path

PROGRAM = "load_orders.py"
TOKEN = "fake-token-not-real"
GOOD = "order,product,quantity\n1,Rice 5 kg,3\n4,Sugar 1 kg,4\n"
BAD = "order,product,quantity\n1,Rice 5 kg,3\n2,Tea 250 g,two\n3,Oil 1 L,0\n4,Sugar 1 kg,4\n5,Pasta 400 g,500\n"
NO_COLUMN = "order,product\n1,Rice 5 kg\n4,Sugar 1 kg\n"
STANDARD = 'orders_file = "data/orders.csv"\nlog_file = "loader.log"\nmax_quantity = 100\n'
not_ready = []
runs = []


def show(state, name, detail="", lines=()):
    print(f"{state:<8} {name:<16}{detail}".rstrip())
    for line in lines:
        print("         " + line)
    if state != "OK":
        not_ready.append(name)


def read(path):
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def last_log_line():
    lines = [one for one in read("loader.log").splitlines() if one.strip()]
    return lines[-1] if lines else ""


def run_day(name, orders, token=TOKEN, config=STANDARD):
    """Write the day, run the program once, and keep everything it said and wrote."""
    Path("data/orders.csv").write_text(orders, encoding="utf-8", newline="\n")
    Path("config.toml").write_text(config, encoding="utf-8", newline="\n")
    for stale in ("loader.log", "out/loaded.jsonl"):
        if Path(stale).exists():
            Path(stale).unlink()
    env = {key: value for key, value in os.environ.items() if key != "SHOP_TOKEN"}
    if token is not None:
        env["SHOP_TOKEN"] = token
    done = subprocess.run([sys.executable, "-B", PROGRAM], stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, env=env, timeout=20)
    written = read("out/loaded.jsonl")
    result = {"name": name, "code": done.returncode, "out": done.stdout, "err": done.stderr,
              "log": read("loader.log"), "written": written, "token": token}
    runs.append(result)
    return result


def restore(original_config, original_orders, original_log):
    Path("config.toml").write_text(original_config, encoding="utf-8", newline="\n")
    Path("data/orders.csv").write_text(original_orders, encoding="utf-8", newline="\n")
    if original_log is None:
        if Path("loader.log").exists():
            Path("loader.log").unlink()
    else:
        Path("loader.log").write_text(original_log, encoding="utf-8", newline="\n")


if not Path("scripts").is_dir():
    print("NOT READY: there is no scripts folder here. Check pwd.")
    sys.exit(1)

right_python = sys.version_info[:2] == (3, 14)
show("OK" if right_python else "WRONG", "Python 3.14", platform.python_version())

program = Path(PROGRAM)
if not program.exists():
    show("MISSING", PROGRAM)
elif not program.read_bytes().isascii():
    show("WRONG", PROGRAM, lines=["A letter is not ASCII. Keep the program in English"])

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)

original_config = read("config.toml")
original_orders = read("data/orders.csv")
original_log = read("loader.log") if Path("loader.log").exists() else None

# 1 - a day where every order is good
good = run_day("good orders", GOOD)
lines = []
if good["code"] != 0:
    lines.append(f"Expected : exit code 0, got {good['code']}")
if len([one for one in good["written"].splitlines() if one.strip()]) != 2:
    lines.append(f"Expected : 2 lines in out/loaded.jsonl, got {len(good['written'].splitlines())}")
if not last_log_line().endswith("INFO Loaded 2, skipped 0"):
    lines.append(f"Last log line: {last_log_line() or 'empty'}")
show("WRONG" if lines else "OK", "good orders", lines=lines)

# 2 - a day with three bad orders in it
bad = run_day("bad orders", BAD)
lines = []
if bad["code"] != 0:
    lines.append(f"Expected : exit code 0, got {bad['code']}")
if len([one for one in bad["written"].splitlines() if one.strip()]) != 2:
    lines.append(f"Expected : 2 lines in out/loaded.jsonl, got {len(bad['written'].splitlines())}")
if bad["log"].count("WARNING") != 3:
    lines.append(f"Expected : 3 WARNING lines in the log, got {bad['log'].count('WARNING')}")
if not last_log_line().endswith("INFO Loaded 2, skipped 3"):
    lines.append(f"Last log line: {last_log_line() or 'empty'}")
show("WRONG" if lines else "OK", "bad orders", lines=lines)

# 3 - no token in the environment
tokenless = run_day("no token", GOOD, token=None)
lines = []
said = (tokenless["out"] + tokenless["err"]).strip().splitlines()
if tokenless["code"] != 1:
    lines.append(f"Expected : exit code 1, got {tokenless['code']}")
if len([one for one in said if one.strip()]) != 1 or "SHOP_TOKEN" not in "".join(said):
    lines.append("Expected : one clear line naming SHOP_TOKEN")
if "Traceback" in tokenless["err"]:
    lines.append("Found    : a traceback. Stop with one line, not a report")
show("WRONG" if lines else "OK", "no token", lines=lines)

# 4 - the orders file is not there
missing = "order,product,quantity\n"
absent = run_day("no orders file", missing, config='orders_file = "data/missing.csv"\nlog_file = "loader.log"\nmax_quantity = 100\n')
lines = []
if absent["code"] != 1:
    lines.append(f"Expected : exit code 1, got {absent['code']}")
if "ERROR" not in absent["log"]:
    lines.append("Expected : an ERROR line in the log")
show("WRONG" if lines else "OK", "no orders file", lines=lines)

# 5 - the quantity column is gone: a broken program, not a broken order
strange = run_day("strange error", NO_COLUMN)
lines = []
if strange["code"] == 0:
    lines += ["The quantity column is gone. That is not a bad order",
              "Expected : KeyError comes out",
              f"Found    : exit code 0, and the error was hidden"]
elif "KeyError" not in strange["err"]:
    lines += ["The quantity column is gone. That is not a bad order",
              "Expected : KeyError comes out",
              f"Found    : exit code {strange['code']}, and no KeyError in the output"]
show("WRONG" if lines else "OK", "strange error", lines=lines)

# 6 - the token must not be in anything the program leaves behind
leaked = []
for one in runs:
    for where, text in (("the screen", one["out"]), ("the error output", one["err"]),
                        ("the log", one["log"]), ("out/loaded.jsonl", one["written"])):
        if one["token"] and one["token"] in text:
            leaked.append(where)
lines = []
if leaked:
    lines = ["The token was printed, logged or written", "Found    : it is in " + ", ".join(sorted(set(leaked)))]
show("WRONG" if lines else "OK", "the secret", lines=lines)

restore(original_config, original_orders, original_log)

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")
