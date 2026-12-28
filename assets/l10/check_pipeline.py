# Checks the exercise of part two of lecture ten. Run it from inside shop-day.
# It imports pipeline.py, makes its own configs, and compares.
# Screen output is ASCII only.
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

SCRIPT = "pipeline.py"

# This runs in a separate Python, so a mistake in your file cannot stop the checker.
# Every probe answers one question; the answers come back as JSON.
CALLER = r"""
import json, sys, traceback
report = {}

def attempt(name, code):
    try:
        return ("returned", eval(code, env))
    except BaseException as error:
        return ("raised", type(error).__name__)

try:
    import pipeline
except BaseException as error:
    print(json.dumps({"import": type(error).__name__ + ": " + str(error)}))
    raise SystemExit

env = dict(vars(pipeline))
report["names"] = [n for n in ("Source", "PipelineConfig") if n in env]

if "Source" in env and "PipelineConfig" in env:
    Source, PipelineConfig = env["Source"], env["PipelineConfig"]
    try:
        orders = Source("orders", "data/orders.csv")
        returns = Source("returns", "data/returns.csv", ";")
        report["source_name"] = [orders.name, orders.path, orders.separator]
        rows = orders.read()
        report["source_rows"] = [len(rows), sorted(rows[0].keys()) if rows else []]
        report["source_semicolon"] = len(returns.read())
    except BaseException as error:
        report["source_error"] = type(error).__name__ + ": " + str(error)
    try:
        config = PipelineConfig("shop day", [orders, returns], "secret-token")
        report["config_fields"] = [config.name, len(config.sources), config.token, config.max_quantity]
        report["config_repr"] = repr(config)
        report["is_source"] = isinstance(config, Source)
        report["sources_are"] = [isinstance(s, Source) for s in config.sources]
        report["has_sources"] = hasattr(config, "sources")
    except BaseException as error:
        report["config_error"] = type(error).__name__ + ": " + str(error)
    try:
        PipelineConfig("bad", [], "t", 0)
        report["limit"] = "no error"
    except ValueError:
        report["limit"] = "ValueError"
    except BaseException as error:
        report["limit"] = type(error).__name__
    try:
        config.max_quantity = 5
        report["frozen"] = "changed:" + str(config.max_quantity)
    except BaseException as error:
        report["frozen"] = "error"
print(json.dumps(report))
"""

not_ready = []


def show(state, name, detail="", lines=()):
    print(f"{state:<8} {name:<16}{detail}".rstrip())
    for line in lines:
        print("         " + line)
    if state != "OK":
        not_ready.append(name)


def ask(path):
    done = subprocess.run(
        [sys.executable, "-B", "-c", CALLER],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=20)
    text = (done.stdout or "").strip().splitlines()
    if not text:
        return {"import": (done.stderr or "no output").strip().splitlines()[-1]}
    try:
        return json.loads(text[-1])
    except Exception:
        return {"import": text[-1]}


if not Path("scripts").is_dir():
    print("NOT READY: there is no scripts folder here. Check pwd.")
    sys.exit(1)

right_python = sys.version_info[:2] == (3, 14)
show("OK" if right_python else "WRONG", "Python 3.14", platform.python_version())

path = Path(SCRIPT)
if not path.exists():
    show("MISSING", SCRIPT)
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
if not path.read_bytes().isascii():
    show("WRONG", SCRIPT, lines=["A letter is not ASCII. Keep the script in English"])
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)

report = ask(path)
if report.get("import"):
    show("WRONG", SCRIPT, lines=["Stopped  : " + report["import"]])
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)

# 1. Source
if report.get("source_error"):
    show("WRONG", "Source", lines=["Stopped  : " + report["source_error"]])
elif report.get("source_name") != ["orders", "data/orders.csv", ","]:
    show("WRONG", "Source", lines=[
        "Source('orders', 'data/orders.csv')",
        "Expected : name orders, path data/orders.csv, separator ,",
        "Found    : " + str(report.get("source_name"))])
elif report.get("source_rows") != [5, ["order", "product", "quantity"]] or report.get("source_semicolon") != 2:
    show("WRONG", "Source", lines=[
        "read() on both files",
        "Expected : 5 rows from orders, 2 rows from returns",
        "Found    : " + str(report.get("source_rows")) + " and " + str(report.get("source_semicolon"))])
else:
    show("OK", "Source")

# 2. PipelineConfig
if report.get("config_error"):
    show("WRONG", "PipelineConfig", lines=["Stopped  : " + report["config_error"]])
elif report.get("config_fields") != ["shop day", 2, "secret-token", 100]:
    show("WRONG", "PipelineConfig", lines=[
        "PipelineConfig('shop day', [orders, returns], token)",
        "Expected : name, two sources, the token, limit 100",
        "Found    : " + str(report.get("config_fields"))])
else:
    show("OK", "PipelineConfig")

# 3. the limit
if report.get("limit") == "ValueError":
    show("OK", "the limit")
else:
    show("WRONG", "the limit", lines=[
        "PipelineConfig('bad', [], 't', 0)",
        "Expected : ValueError",
        "Found    : " + str(report.get("limit"))])

# 4. no changes
if str(report.get("frozen")) == "error":
    show("OK", "no changes")
else:
    show("WRONG", "no changes", lines=[
        "config.max_quantity = 5, after it was made",
        "Expected : an error",
        "Found    : no error, and it was changed"])

# 5. the token
if "secret-token" in str(report.get("config_repr", "")):
    show("WRONG", "the token", lines=["print(config) shows the token"])
else:
    show("OK", "the token")

# 6. has, not is
if report.get("is_source") is False and report.get("has_sources") is True and all(report.get("sources_are") or []):
    show("OK", "has, not is")
else:
    show("WRONG", "has, not is", lines=[
        "isinstance(config, Source) and config.sources",
        "Expected : not a Source, and its sources are",
        "Found    : " + str(report.get("is_source")) + " and " + str(report.get("sources_are"))])

# 7. run_day.py: the program of the day still runs
day = Path("run_day.py")
if not day.exists():
    show("MISSING", "run_day.py")
else:
    env = dict(os.environ)
    env.setdefault("SHOP_TOKEN", "check-token")
    done = subprocess.run([sys.executable, "-B", "run_day.py"], stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, timeout=30, env=env)
    out = (done.stdout or "").strip().splitlines()
    if done.returncode != 0 or len(out) != 3:
        last = ((done.stderr or "").strip().splitlines() or ["no output"])[-1]
        show("WRONG", "run_day.py", lines=[
            "python run_day.py",
            "Expected : three lines, no error",
            "Found    : " + (last if done.returncode else str(len(out)) + " lines")])
    else:
        show("OK", "run_day.py")

if not_ready:
    print("NOT READY: " + ", ".join(not_ready))
    sys.exit(1)
print("READY")
