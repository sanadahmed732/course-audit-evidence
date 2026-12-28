# Checks the two tables of lecture seventeen. Run it from inside shop-db, after source pg.env:
#   python ../check_db.py --part 1
#   python ../check_db.py --part 2
# It connects to PostgreSQL with psql, as you do. It makes a new, empty database, runs YOUR files in it,
# compares, tries bad rows, and removes that database. Then it reads your tables in shop.
# It changes nothing in shop, and nothing in your files. Screen output is ASCII only.
import argparse
import csv
import io
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SUPPLIERS = [["1", "Delta Foods", "0042", "2024-03-10"], ["2", "Nile Paper", "0107", "2025-01-22"],
             ["3", "Cairo Oils", "", "2026-06-05"]]
PRODUCTS = [["1", "1", "Rice 5 kg", "210.50", "t"], ["2", "1", "Pasta 400 g", "19.50", "t"], ["3", "2", "Notebook", "35.25", "t"]]
READ_SUPPLIERS = "SELECT supplier_id, name, code, since FROM stock.suppliers ORDER BY supplier_id"
READ_PRODUCTS = "SELECT product_id, supplier_id, name, price, active FROM stock.products ORDER BY product_id"
ADD_SUPPLIER = "INSERT INTO stock.suppliers (supplier_id, name, code, since) VALUES "
ADD_PRODUCT = "INSERT INTO stock.products (product_id, supplier_id, name, price) VALUES "
WHOLE = {"integer", "bigint", "smallint"}
TRY = f"check_stock_{os.getpid()}"
not_ready = []


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        print("         " + ascii(line)[1:-1][:110], flush=True)
    if problems:
        not_ready.append(name)


def finish():
    if not_ready:
        print("NOT READY: " + ", ".join(not_ready))
        sys.exit(1)
    print("READY")
    sys.exit()


def psql(database, *words):
    """Run psql once. It never asks for a password: it takes the one from pg.env."""
    settings = os.environ | {"PGDATABASE": database, "PGCLIENTENCODING": "UTF8", "PGCONNECT_TIMEOUT": "10"}
    command = [PSQL, "-X", "-w", "-v", "ON_ERROR_STOP=1", *words]
    try:
        done = subprocess.run(command, env=settings, stdin=subprocess.DEVNULL, capture_output=True,
                              encoding="utf-8", errors="replace", timeout=90)
        return done.returncode, done.stdout, done.stderr
    except subprocess.TimeoutExpired:
        return 3, "", "ERROR: still running after 90 seconds"


def error(text):
    """The line that says what went wrong."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    line = next((line for line in lines if "ERROR" in line or "FATAL" in line or "failed" in line), lines[0] if lines else "(nothing)")
    return line.rpartition(" failed: ")[2]


def rows(database, question):
    code, screen, errors = psql(database, "--csv", "-t", "-c", question)
    return (None, error(errors)) if code else (list(csv.reader(io.StringIO(screen))), "")


def refusal(database, *statements):
    """Try it, then take it back. Return the code of the refusal, or None when it was accepted."""
    text = "BEGIN; " + " ".join(statement + ";" for statement in statements) + " ROLLBACK"
    code, _, errors = psql(database, "-v", "VERBOSITY=sqlstate", "-c", text)
    found = re.search(r"ERROR:\s+(\w{5})\b", errors)
    return found[1] if found else ("?" if code else None)


def compare(database, question, expected, names):
    """The first value that is not as expected."""
    found, problem = rows(database, question)
    if problem:
        return [problem]
    for right in expected:
        row = next((one for one in found if one[0] == right[0]), None)
        if row is None:
            return [f"Expected : a row with {names[0]} {right[0]}", "Found    : no such row"]
        for name, wanted, value in zip(names, right, row):
            if value != wanted:
                return [f"{names[0]} {right[0]}, {name}", f"Expected : {wanted or '(empty)'}", f"Found    : {value or '(empty)'}"]
    if len(found) != len(expected):
        return [f"Expected : {len(expected)} rows", f"Found    : {len(found)} rows"]
    return []


def columns(table, rules):
    """The type of each column, and which ones may be empty. A rule is a name, the types that fit, and the words for them."""
    question = ("SELECT attname, format_type(atttypid, atttypmod), attnotnull FROM pg_attribute "
                f"WHERE attrelid = 'stock.{table}'::regclass AND attnum > 0 AND NOT attisdropped")
    found, problem = rows(TRY, question)
    if problem:
        return [problem]
    kinds = {name: (kind, full == "t") for name, kind, full in found}
    for name, fits, words, full in rules:
        if name not in kinds:
            return [f"There is no column {name} in stock.{table}"]
        kind, always = kinds[name]
        if not fits(kind):
            return [f"{name}", f"Expected : a type for {words}", f"Found    : {kind}"]
        if always != full:
            return [f"{name}", f"Expected : {'always there' if full else 'may be empty'}", f"Found    : {'always there' if always else 'may be empty'}"]
    return []


def text(kind):
    return kind == "text" or kind.startswith("character varying")


def primary(table, key, again):
    """The primary key, by asking for the same number twice."""
    question = ("SELECT attname FROM pg_index JOIN pg_attribute ON attrelid = indrelid AND attnum = ANY (indkey) "
                f"WHERE indisprimary AND indrelid = 'stock.{table}'::regclass")
    found, problem = rows(TRY, question)
    if problem:
        return [problem]
    if found != [[key]]:
        return [f"Expected : the primary key of stock.{table} is {key}", f"Found    : {', '.join(one[0] for one in found) or 'no primary key'}"]
    return [] if refusal(TRY, again) else ["The same number was accepted twice"]


def relation():
    """What the foreign key must refuse."""
    code = refusal(TRY, ADD_PRODUCT + "(901, 999, 'Check', 50)")
    if code is None:
        return ["Tried : a product of supplier 999, and there is no supplier 999", "Expected : refused", "Found    : accepted"]
    if code != "23503":
        return ["Tried : a product of supplier 999", "Expected : refused by a foreign key, 23503", f"Found    : {code}"]
    code = refusal(TRY, ADD_PRODUCT + "(901, 1, 'Check', 50)", "DELETE FROM stock.suppliers WHERE supplier_id = 1")
    if code not in ("23503", "23001"):
        return ["Tried : delete supplier 1, who has products", "Expected : refused", f"Found    : {'accepted' if code is None else code}"]
    return []


def constraints():
    for tried, code, statement in (
            ("a price of 0", "23514", ADD_PRODUCT + "(902, 1, 'Check', 0)"),
            ("a price under 0", "23514", ADD_PRODUCT + "(902, 1, 'Check', -5)"),
            ("a second supplier with the code 0042", "23505", ADD_SUPPLIER + "(902, 'Check', '0042', '2026-01-01')")):
        found = refusal(TRY, statement)
        if found != code:
            return [f"Tried : {tried}", "Expected : refused", f"Found    : {'accepted' if found is None else 'refused for another reason, ' + found}"]
    if refusal(TRY, ADD_PRODUCT + "(902, 1, 'Check', 0.50)", ADD_SUPPLIER + "(902, 'Check', NULL, '2026-01-01')"):
        return ["Tried : a price of 0.50, and a second supplier with no code", "Expected : accepted", "Found    : refused"]
    found, problem = rows(TRY, "BEGIN; " + ADD_PRODUCT + "(902, 1, 'Check', 50) RETURNING active; ROLLBACK")
    values = [one for one in found or [] if one and one[0] in ("t", "f", "")]
    return [] if not problem and values and values[0] == ["t"] else ["Tried : a product that says nothing about active", "Expected : active is true", f"Found    : {problem or 'it is not'}"]


def read_back():
    code, screen, errors = psql(TRY, "--csv", "-t", "-f", "stock_read.sql")
    if code:
        return [error(errors)]
    found = [one for one in csv.reader(io.StringIO(screen)) if one]
    right = [sorted(one) for one in PRODUCTS[:2]]
    if sorted(sorted(one) for one in found) == sorted(right):
        return []
    if len(found) == 2 and len(found[0]) == 5:
        other = next(one for one in found if sorted(one) not in right)
        return ["Expected : products 1 and 2, as TASK.md says", "Found    : " + ", ".join(other)]
    return ["Expected : products 1 and 2, every column", f"Found    : {len(found)} rows, {len(found[0]) if found else 0} columns"]


def refused():
    lines = [line.strip() for line in Path("stock_refused.sql").read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()]
    why = [line for line in lines if line.startswith("--")]
    if not why or len(why[0].lstrip("- ").split()) < 4:
        return ["The line that starts with -- does not say why"]
    statement = " ".join(line for line in lines if not line.startswith("--")).rstrip("; ")
    if ";" in statement or not statement.upper().startswith("INSERT"):
        return ["Expected : one INSERT"]
    code = refusal(TRY, statement)
    if code == "23503":
        return []
    return ["Expected : refused by the foreign key, 23503", f"Found    : {'accepted' if code is None else 'refused for another reason, ' + code}"]


def git(*words):
    return subprocess.run(["git", *words], capture_output=True, encoding="utf-8", errors="replace").stdout.splitlines()


def saved(part):
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    if "pg.env" in git("ls-files"):
        return ["pg.env is in Git, and it holds your password", "Take it out: git rm --cached pg.env"]
    changed = [line[3:].strip('"') for line in git("status", "--porcelain", "--untracked-files=all")]
    return ["Not committed : " + ", ".join(changed)] if part == 2 and changed else []


reader = argparse.ArgumentParser(prog="check_db.py", description="Check the two tables of lecture seventeen")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("pg.env").exists():
    print("NOT READY: this is not shop-db. Check pwd.")
    sys.exit(1)
PSQL = shutil.which("psql")
if not PSQL or not os.environ.get("PGPASSWORD"):
    print("NOT READY: this window does not know PostgreSQL. Type source pg.env, then ask again.")
    sys.exit(1)

version, problem = rows("postgres", "SHOW server_version")
number = version[0][0].split()[0] if version else "no answer"
show(f"PostgreSQL {number}", [problem] if problem else [] if int(number.split(".")[0]) >= 18 else ["Expected : 18"])
if problem:
    finish()

files = ["stock_schema.sql", "stock_data.sql"] + (["stock_changes.sql"] if part == 2 else [])
extra = ["stock_read.sql", "stock_refused.sql"] if part == 2 else []
lost = [name for name in files + extra if not Path(name).exists()]
show("your files", [f"There is no {name}" for name in lost])
if lost:
    finish()

try:
    code, _, errors = psql("postgres", "-c", f"CREATE DATABASE {TRY}")
    if code:
        show("a new database", [error(errors)])
        finish()
    # The schema file twice: it must be able to start again from nothing.
    for name in [files[0], *files]:
        code, _, errors = psql(TRY, "-f", name)
        if code:
            show("your files run", [error(errors)])
            finish()
    show("your files run", [])
    show("stock.suppliers", columns("suppliers", [
        ("supplier_id", WHOLE.__contains__, "a whole number", True), ("name", text, "words", True),
        ("since", "date".__eq__, "a day", True)]) or compare(TRY, READ_SUPPLIERS, SUPPLIERS, ["supplier_id", "name", "code", "since"])
        or columns("suppliers", [("code", text, "words", False)])
        or primary("suppliers", "supplier_id", ADD_SUPPLIER + "(1, 'Check', NULL, '2026-01-01')"))
    if part == 2:
        show("stock.products", columns("products", [
            ("product_id", WHOLE.__contains__, "a whole number", True), ("supplier_id", WHOLE.__contains__, "a whole number", True),
            ("name", text, "words", True), ("price", lambda kind: re.fullmatch(r"numeric\(\d+,2\)", kind), "money, two digits after the point", True),
            ("active", "boolean".__eq__, "yes or no", True)])
            or compare(TRY, READ_PRODUCTS, PRODUCTS, ["product_id", "supplier_id", "name", "price", "active"])
            or primary("products", "product_id", ADD_PRODUCT + "(1, 1, 'Check', 50)"))
        problems = relation()
        show("the foreign key", problems)
        show("the constraints", constraints())
        show("stock_read.sql", read_back())
        if not problems:
            show("stock_refused.sql", refused())
finally:
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {TRY} WITH (FORCE)")

live = compare("shop", READ_SUPPLIERS, SUPPLIERS, ["supplier_id", "name", "code", "since"])
if part == 2:
    live = live or compare("shop", READ_PRODUCTS, PRODUCTS, ["product_id", "supplier_id", "name", "price", "active"])
show("the database shop", live)
show("Git", saved(part))
finish()
