# Checks the ERD and the tables of lecture twenty-five. Run it from inside shop-model:
#   python ../check_model.py --part 1
#   python ../check_model.py --part 2     after source ../../17/shop-db/pg.env
# Part one reads erd.md, and compares every table, key and line with the sentences of TASK.md. It needs no database.
# Part two makes a new database, and removes it at the end. It never touches yours. It puts the sheet there, runs YOUR two
# files, and looks for each row and each pound. Then it changes, adds and deletes, and looks at what broke.
# At the end other purchases arrive, and your files run again.
# Screen output is ASCII only.
import argparse
import csv
import io
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HOUSE = f"check_tanta_{os.getpid()}"
not_ready = []

# Part one: which facts belong to which table, what the keys are, and what the sentences of TASK.md say about each line.
FACTS = {
    "customers": ("customer_id", "card", "name", "phone"),
    "orders": ("order_id", "customer_id", "driver_id", "ordered_on"),
    "products": ("product_id", "name", "unit"),
    "lines": ("order_id", "product_id", "quantity", "price"),
    "drivers": ("driver_id", "name", "phone"),
    "payments": ("payment_id", "order_id", "paid_on", "amount"),
    "suppliers": ("supplier_id", "name", "phone"),
    "supplies": ("supplier_id", "product_id", "cost"),
}
PRIMARY = {name: {facts[0]} for name, facts in FACTS.items()} | {"lines": {"order_id", "product_id"}, "supplies": {"supplier_id", "product_id"}}
FOREIGN = {"orders": {"customer_id", "driver_id"}, "lines": {"order_id", "product_id"}, "payments": {"order_id"}, "supplies": {"supplier_id", "product_id"}}
RULES = {
    ("customers", "orders"): ("||", "o{", "1. A new customer has no order yet. An order belongs to one customer"),
    ("orders", "lines"): ("||", "|{", "2. An order has at least one line"),
    ("products", "lines"): ("||", "o{", "2. A product is in many lines, or in none yet"),
    ("orders", "payments"): ("||", "o{", "3. An order may be paid in parts, or not yet. Each payment is for one order"),
    ("drivers", "orders"): ("|o", "o{", "4 and 5. A new driver has no order yet, and an order may have no driver"),
    ("suppliers", "supplies"): ("||", "|{", "6. We write a supplier down only when he sells us at least one"),
    ("products", "supplies"): ("||", "o{", "7. A product can come from many suppliers, or from none yet"),
}
WHY = {
    ("orders", "payment_id"): "Then an order has room for one payment only, and rule 3 says: in parts",
    ("drivers", "order_id"): "Then a driver takes one order only, and rule 4 says: many",
    ("customers", "order_id"): "Then a customer has one order only, and rule 1 says: many",
    ("products", "supplier_id"): "Then a product has one supplier only, and rule 7 says: many",
    ("products", "cost"): "Each supplier has his own cost for it, so the cost belongs to the two together: supplies",
    ("suppliers", "product_id"): "Then a supplier sells one product only, and rule 6 says: many",
    ("suppliers", "cost"): "He has another cost for each product, so the cost belongs to the two together: supplies",
    ("products", "price"): "The price of the day belongs to the line. Tomorrow it changes, and the old orders must not",
    ("lines", "name"): "The name is in products already. A copy will be old one day",
    ("payments", "customer_id"): "The order already knows its customer. A copy will be wrong one day",
}
LINK = re.compile(r"(\w+)\s+(\|\||\|o|\}o|\}\|)(?:--|\.\.)(\|\||o\||o\{|\|\{)\s+(\w+)\s*:\s*(.+)")
FACT = re.compile(r'(\w+)\s+(\w+)\s*((?:(?:PK|FK|UK)(?:\s*,\s*)?)*)\s*(?:"[^"]*")?')

# Part two: the sheet, the purchases that arrive later, and where each fact lives.
SHEET = """
CREATE SCHEMA old;
CREATE TABLE old.buying (buy_id integer, bought_on date, code text, supplier text, phone text,
    item_1 text, unit_1 text, qty_1 integer, cost_1 numeric(10,2), item_2 text, unit_2 text, qty_2 integer, cost_2 numeric(10,2));
INSERT INTO old.buying VALUES
    (1, '2026-11-25', 'S1', 'Nile Foods', '010-0101', 'Rice', 'kg', 100, 22.00, 'Oil', 'bottle', 40, 60.00),
    (2, '2026-12-02', 'S2', 'Delta Trade', '010-0102', 'Tea', 'box', 50, 14.00, NULL, NULL, NULL, NULL),
    (3, '2026-12-09', 'S1', 'Nile Foods', '010-0108', 'Rice', 'kg', 80, 24.00, NULL, NULL, NULL, NULL),
    (4, '2026-12-14', 'S3', 'Nile Foods', '010-0103', 'Oil', 'bottle', 30, 58.00, 'Sugar', 'kg', 60, 18.00),
    (5, '2026-12-19', 'S2', 'Delta Trade', '010-0102', 'Tea', 'box', 40, 15.00, 'Oil', 'bottle', 20, 61.00);
"""
# Number 7 was written down late: its date is older than the date of number 6. And number 8 brings a new supplier and a new item.
LATER = """
INSERT INTO old.buying VALUES
    (6, '2026-12-28', 'S3', 'Nile Foods Alex', '010-0203', 'Rice', 'kg', 25, 25.00, 'Oil', 'bottle', 10, 58.00),
    (7, '2026-12-20', 'S3', 'Nile Foods', '010-0103', 'Oil', 'bottle', 10, 58.00, NULL, NULL, NULL, NULL),
    (8, '2027-01-03', 'S4', 'Canal Sweets', '010-0104', 'Dates', 'box', 5, 90.00, 'Tea', 'box', 5, 15.00);
"""
TABLES = {
    "suppliers": ("code", "supplier", "phone"),
    "items": ("item", "unit"),
    "buys": ("buy_id", "bought_on", "code"),
    "buy_lines": ("buy_id", "item", "quantity", "cost"),
}
KEYS = {"suppliers": ["code"], "items": ["item"], "buys": ["buy_id"], "buy_lines": ["buy_id", "item"]}
BOTH = "SELECT buy_id, item_1 AS item, unit_1 AS unit, qty_1 AS quantity, cost_1 AS cost FROM old.buying UNION ALL SELECT buy_id, item_2, unit_2, qty_2, cost_2 FROM old.buying WHERE item_2 IS NOT NULL"
RIGHT = {
    "suppliers": "SELECT DISTINCT ON (code) code, supplier, phone FROM old.buying ORDER BY code, bought_on DESC",
    "items": f"SELECT DISTINCT item, unit FROM ({BOTH}) AS b ORDER BY item",
    "buys": "SELECT buy_id, bought_on, code FROM old.buying ORDER BY buy_id",
    "buy_lines": f"SELECT buy_id, item, quantity, cost FROM ({BOTH}) AS b ORDER BY buy_id, item",
}
CHANGES = (
    ("phone", "suppliers", "code", "S1", "010-0999"),
    ("supplier", "suppliers", "code", "S1", "Nile Group"),
    ("unit", "items", "item", "Rice", "bag"),
    ("bought_on", "buys", "buy_id", "1", "2026-11-26"),
    ("code", "buys", "buy_id", "1", "S2"),
)


def show(name, problems, more=""):
    print(f"{'WRONG' if problems else 'OK':<8} {name:<18} {more}".rstrip(), flush=True)
    for line in problems:
        print("         " + line.encode("ascii", "backslashreplace").decode()[:110], flush=True)
    if problems:
        not_ready.append(name)


def finish():
    if not_ready:
        print("NOT READY: " + ", ".join(not_ready))
        sys.exit(1)
    print("READY")
    sys.exit()


def read_erd():
    """The tables and the lines of erd.md. A line is (one, sign, sign, other)."""
    tables, links, inside, name = {}, [], False, None
    if not Path("erd.md").exists():
        raise RuntimeError("There is no such file here")
    for number, line in enumerate(Path("erd.md").read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        line = line.strip()
        if line.startswith("```"):
            inside = line == "```mermaid"
        elif not inside or not line or line == "erDiagram" or line.startswith("%%"):
            continue
        elif name:
            fact = FACT.fullmatch(line)
            if line == "}":
                name = None
            elif not fact:
                raise RuntimeError(f"Line {number}: expected a type, a name, and then PK or FK")
            elif fact[2] in tables[name]:
                raise RuntimeError(f"Line {number}: {name} has {fact[2]} twice")
            else:
                tables[name][fact[2]] = set(re.findall("PK|FK|UK", fact[3]))
        elif re.fullmatch(r"\w+\s*\{", line):
            name = line.rstrip("{ ")
            if name in tables:
                raise RuntimeError(f"Line {number}: {name} is here twice")
            tables[name] = {}
        elif LINK.fullmatch(line):
            links.append(LINK.fullmatch(line).groups()[:4])
        else:
            raise RuntimeError(f"Line {number}: this is not a table and not a link")
    return tables, links


def check_tables(tables, links):
    drawn = set(tables) | {one for link in links for one in (link[0], link[3])}
    return [f"There is no {name}" for name in FACTS if name not in tables] + [f"{name} is not in TASK.md" for name in sorted(drawn - set(FACTS))]


def check_facts(tables, links):
    problems = []
    for name, facts in FACTS.items():
        for fact in tables[name]:
            if fact in facts:
                continue
            if fact == "total":
                problems += [f"{name} has total", "It is counted from quantity and price. Written down, it will be wrong one day"]
            else:
                homes = [home for home, inside in FACTS.items() if fact in inside]
                problems += [f"{name} has {fact}", WHY.get((name, fact)) or (f"It belongs to {' and '.join(homes)}" if homes else "It is not in TASK.md")]
        problems += [f"{name} has no {fact}" for fact in facts if fact not in tables[name]]
    return problems


def check_keys(tables, links):
    problems = []
    for name, facts in tables.items():
        for mark, right in (("PK", PRIMARY[name]), ("FK", FOREIGN.get(name, set()))):
            found = {fact for fact, marks in facts.items() if mark in marks}
            if found != right:
                problems.append(f"{name}, {mark}: Expected {' and '.join(sorted(right)) or 'none'}. Found {' and '.join(sorted(found)) or 'none'}")
    return problems


def check_links(tables, links):
    problems, found = [], {}
    turned = {"||": "||", "|o": "o|", "}o": "o{", "}|": "|{", "o|": "|o", "o{": "}o", "|{": "}|"}
    for one, left, right, other in links:
        if (other, one) in RULES:
            one, left, right, other = other, turned[right], turned[left], one
        if (one, other) not in RULES:
            more = "Many to many needs the table in the middle: supplies" if {one, other} == {"products", "suppliers"} else "No sentence asks for this one"
            problems += [f"{one} to {other}: a line too many", more]
        elif (one, other) in found:
            problems.append(f"{one} to {other}: two lines")
        found[one, other] = (left, right)
    for (one, other), (left, right, rule) in RULES.items():
        if (one, other) not in found:
            problems += [f"{one} to {other}: no line", f"Rule     : {rule}"]
        elif found[one, other] != (left, right):
            a, b = found[one, other]
            problems += [f"Expected : {one} {left}--{right} {other}", f"Found    : {one} {a}--{b} {other}", f"Rule     : {rule}"]
    return problems


def psql(database, *words, given=None):
    """Run psql once. It never asks for a password: it takes the one from pg.env."""
    env = os.environ | {"PGDATABASE": database, "PGCLIENTENCODING": "UTF8", "PGCONNECT_TIMEOUT": "10"}
    try:
        done = subprocess.run([PSQL, "-X", "-w", *words], env=env, input=given or "", capture_output=True, encoding="utf-8", errors="replace", timeout=60)
        return done.returncode, done.stdout, done.stderr
    except subprocess.TimeoutExpired:
        return 3, "", "ERROR: still running after 60 seconds"


def error(text):
    """The first line that says what went wrong."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    line = next((line for line in lines if "rror:" in line.lower() or "FATAL" in line or "No such file" in line), lines[0] if lines else "(nothing)")
    return line.rpartition(" failed: ")[2]


def ours(text):
    """Work of the checker itself: the rows of the last question, with no names of columns."""
    code, screen, errors = psql(HOUSE, "-q", "--csv", "-t", "-v", "ON_ERROR_STOP=1", "-f", "-", given=text)
    if code:
        raise RuntimeError(error(errors))
    return [row for row in csv.reader(io.StringIO(screen)) if row]


def attempt(text, look="SELECT 1"):
    """Do something, look at the result, and take it back. Gives the code of the error too, if there was one."""
    code, screen, errors = psql(HOUSE, "-q", "--csv", "-t", "-v", "ON_ERROR_STOP=1", "-v", "VERBOSITY=sqlstate", "-f", "-", given=f"BEGIN;\n{text}\n;{look};\nROLLBACK;\n")
    state = re.search(r"ERROR:\s+(\w{5})", errors)
    return state[1] if state else "", [row for row in csv.reader(io.StringIO(screen)) if row]


def run(name):
    """Runs one of your files, as you do, and says what stopped it."""
    file = Path("buying", f"{name}.sql")
    if not file.exists():
        raise RuntimeError("There is no such file here")
    for one in re.findall(r"^\s*\\\S+", file.read_text(encoding="utf-8", errors="replace"), re.MULTILINE):
        if one.strip() != r"\echo":
            raise RuntimeError(f"Expected : SQL only, and not {one.strip()}")
    code, _, errors = psql(HOUSE, "-q", "-f", str(file))
    if code or "ERROR" in errors or "error:" in errors:
        raise RuntimeError(error(errors))


def inside():
    """The columns of each table in the schema buying."""
    found = {}
    for table, column in ours("SELECT c.relname, a.attname FROM pg_class AS c JOIN pg_namespace AS n ON n.oid = c.relnamespace JOIN pg_attribute AS a ON a.attrelid = c.oid "
                              "WHERE n.nspname = 'buying' AND c.relkind IN ('r', 'p') AND a.attnum > 0 AND NOT a.attisdropped ORDER BY c.oid, a.attnum"):
        found.setdefault(table, []).append(column)
    return found


def look_tables():
    run("tables")
    found = inside()
    problems = [f"There is no buying.{name}" for name in TABLES if name not in found] + [f"buying.{name} is not in TASK.md" for name in found if name not in TABLES]
    if problems:
        return problems
    known = {fact for facts in TABLES.values() for fact in facts}
    problems = [f"{name} has {column}, and TASK.md does not" for name, columns in found.items() for column in columns if column not in known]
    for name, facts in TABLES.items():
        for fact in facts:
            if fact not in found[name]:
                problems.append(f"{name} has no {fact}")
                if fact == "cost":
                    problems.append("Rice was bought at 22.00 and at 24.00. Only the line knows which one it was")
    if problems:
        return problems
    for name, right in KEYS.items():
        key = [row[0] for row in ours("SELECT a.attname FROM pg_index AS i JOIN pg_attribute AS a ON a.attrelid = i.indrelid AND a.attnum = ANY (i.indkey) "
                                      f"WHERE i.indisprimary AND i.indrelid = 'buying.{name}'::regclass ORDER BY a.attnum")]
        if sorted(key) != sorted(right):
            problems.append(f"{name}, PRIMARY KEY: Expected {' and '.join(right)}. Found {' and '.join(key) or 'none'}")
    return problems


def line(row):
    return " | ".join(cell or "NULL" for cell in row)


def look_rows():
    """Nothing lost, nothing doubled, and the newest phone."""
    for name, question in RIGHT.items():
        order = ", ".join(KEYS[name])
        right, found = ours(question), ours(f"SELECT {', '.join(TABLES[name])} FROM buying.{name} ORDER BY {order}")
        lost, extra = [row for row in right if row not in found], [row for row in found if row not in right]
        if lost or extra or len(right) != len(found):
            problems = [f"{name}: Expected {len(right)} rows. Found {len(found)}"]
            problems += [f"Expected : {line(row)}" for row in lost[:1]] + [f"Found    : {line(row)}" for row in extra[:1]]
            if name == "buy_lines":
                was, now = (sum(int(row[2] or 0) * float(row[3] or 0) for row in rows) for rows in (right, found))
                if was != now:
                    problems.append(f"The sheet has {was:.2f} in all, and buy_lines has {now:.2f}")
            return problems
    return []


def look_fill():
    run("fill")
    return look_rows()


def look_update():
    """Change a fact in its own table, and look for an old copy somewhere else."""
    found = inside()
    for fact, home, key, value, new in CHANGES:
        for name, columns in found.items():
            if fact not in columns or name == home or (fact == "code" and name == "suppliers"):
                continue
            if key not in columns:
                return [f"{fact} is in {home}, and in {name} too"]
            state, rows = attempt(f"UPDATE buying.{home} SET {fact} = '{new}' WHERE {key} = '{value}'",
                                  f"SELECT DISTINCT coalesce({fact}::text, 'nothing') FROM buying.{name} WHERE {key} = '{value}' AND {fact}::text IS DISTINCT FROM '{new}'")
            if state or rows:
                return [f"The {fact} of {value} is now {new} in {home}", f"{name} still says {rows[0][0] if rows else 'the old one'}. Two places, two answers"]
    return []


def look_insert():
    """What the shop must be able to write, and what it must not."""
    if attempt("INSERT INTO buying.items (item, unit) VALUES ('Salt', 'kg')")[0]:
        return ["Salt has no purchase yet, and there is no place for it"]
    if attempt("INSERT INTO buying.suppliers (code, supplier, phone) VALUES ('S8', 'New Mill', '010-0108')")[0]:
        return ["S8 sold us nothing yet, and there is no place for him"]
    for text, why in (
        ("suppliers (code, supplier, phone) VALUES ('S1', 'Other', '010-0100')", "The code S1 went in twice"),
        ("items (item, unit) VALUES ('Rice', 'bag')", "Rice went in twice"),
        ("buys (buy_id, bought_on, code) VALUES (1, '2026-12-23', 'S2')", "Purchase 1 went in twice"),
        ("buy_lines (buy_id, item, quantity, cost) VALUES (1, 'Rice', 1, 1.00)", "Rice went in twice in purchase 1"),
        ("buys (buy_id, bought_on, code) VALUES (90, '2026-12-23', 'S9')", "A purchase went in for S9, and there is no S9: an orphan"),
        ("buys (buy_id, bought_on, code) VALUES (90, '2026-12-23', NULL)", "A purchase went in with no supplier"),
        ("buy_lines (buy_id, item, quantity, cost) VALUES (90, 'Rice', 1, 1.00)", "A line went in for purchase 90, and there is no 90: an orphan"),
        ("buy_lines (buy_id, item, quantity, cost) VALUES (2, 'Gold', 1, 1.00)", "A line went in for Gold, and there is no Gold in items: an orphan"),
    ):
        if not attempt(f"INSERT INTO buying.{text}")[0].startswith("23"):
            return [why]
    return []


def look_delete():
    """What goes away with something else, and what must stay."""
    for home, key, value, child, what in (("suppliers", "code", "S1", "buys", "supplier"), ("items", "item", "Rice", "buy_lines", "item")):
        state, _ = attempt(f"DELETE FROM buying.{home} WHERE {key} = '{value}'")
        if not state.startswith("23"):
            return [f"The {what} {value} was deleted, and {child} still needs it"]
    _, rows = attempt("DELETE FROM buying.buy_lines WHERE buy_id IN (2, 5);\nDELETE FROM buying.buys WHERE buy_id IN (2, 5)", "SELECT phone FROM buying.suppliers WHERE code = 'S2'")
    if rows != [["010-0102"]]:
        return ["The purchases of S2 were deleted, and his phone went with them"]
    return []


def look_again():
    """The two files once more: first on the same sheet, and then after three more purchases."""
    run("fill")
    problems = look_rows()
    if problems:
        return ["fill.sql ran twice", *problems]
    ours(LATER)
    run("tables")
    run("fill")
    problems = look_rows()
    return ["Three more purchases came, and both files ran again", *problems] if problems else []


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], capture_output=True, encoding="utf-8", errors="replace")
    names = [one[3:].strip('"') for one in done.stdout.splitlines()]
    return ["Not committed : " + ", ".join(names)] if names else []


def in_order(steps):
    """Each step needs the one before it, so the first problem stops the rest."""
    stopped = False
    for name, look in steps:
        if stopped:
            print(f"{'NOT RUN':<8} {name}")
            continue
        try:
            problems = look()
        except RuntimeError as problem:
            problems = [str(problem)]
        show(name, problems[:5])
        stopped = bool(problems)


reader = argparse.ArgumentParser(prog="check_model.py", description="Check the ERD and the tables of lecture twenty-five")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("draw_erd.py").exists():
    print("NOT READY: this is not shop-model. Check pwd.")
    sys.exit(1)
if part == 1:
    try:
        tables, links = read_erd()
    except RuntimeError as problem:
        show("erd.md", [str(problem)])
        finish()
    show("tables", check_tables(tables, links))
    if not not_ready:
        for name, check in (("facts", check_facts), ("keys", check_keys), ("links", check_links)):
            show(name, check(tables, links)[:6])
    finish()

PSQL = shutil.which("psql")
if not PSQL or not os.environ.get("PGPASSWORD"):
    print("NOT READY: this window does not know PostgreSQL. Type source ../../17/shop-db/pg.env, then ask again.")
    sys.exit(1)
code, version, errors = psql("postgres", "-At", "-c", "SHOW server_version")
if code:
    show("PostgreSQL", [error(errors)])
    finish()
show("PostgreSQL", [], version.split()[0])
code, _, errors = psql("postgres", "-c", f"CREATE DATABASE {HOUSE}")
if code:
    show("new database", [error(errors)])
    finish()
try:
    ours(SHEET)
    in_order((("buying/tables.sql", look_tables), ("buying/fill.sql", look_fill), ("change a fact", look_update),
              ("add a fact", look_insert), ("delete a fact", look_delete), ("run it again", look_again)))
finally:
    psql("postgres", "-c", f"DROP DATABASE IF EXISTS {HOUSE} WITH (FORCE)")
show("Git", saved())
finish()
