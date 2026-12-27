"""Builds out/BEATSET-L10.json (lecture 10, part one) from the kit's cue list.

Every typed line is the kit's line, character for character. The gui vocabulary is the
harness's: open/save/typeat/key/wait/termfocus/fitcode. afterSha is computed here from the
exact file text each page must leave behind, so the harness compares content, not intent.
"""
import hashlib, json
from pathlib import Path

REPO = '/d/a/course-audit-evidence/course-audit-evidence'
AUDIO = {2: 16.68, 3: 15.16, 4: 17.16, 6: 14.04, 7: 15.16, 9: 13.68, 11: 15.76,
         12: 14.80, 14: 14.00, 15: 15.88, 19: 15.20, 1: 13.84}


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def new_file(path, lines, type_ms):
    body = "\n".join(lines) + "\n"
    return (["key:^n", "wait:700", "save:" + path, "wait:1600",
             "typeat:" + body, "key:^s", "wait:1400", "wait:150",
             "key:{HOME}", "wait:150", "termfocus", "wait:500"],
            body)


def goto(n):
    return ["key:^g", "wait:400", "typeat:%d" % n, "wait:300", "key:{ENTER}", "wait:300"]


def replace(n, text):
    # two Homes: VS Code's Home stops at the first non-space character, so one Home leaves an
    # indented line's leading spaces in place and the typed line keeps them.
    return goto(n) + ["key:{HOME}", "wait:150", "key:{HOME}", "wait:150", "key:+{END}",
                      "wait:200", "typeat:" + text, "wait:300"]


def insert_after(n, text):
    return goto(n) + ["key:{END}", "wait:200", "key:{ENTER}", "wait:400",
                      "typeat:" + text, "wait:300"]


def insert_before(n, text):
    return goto(n) + ["key:{HOME}", "wait:200", "key:{ENTER}", "wait:400",
                      "key:{UP}", "wait:150", "typeat:" + text, "wait:300"]


def delete_line(n):
    return goto(n) + ["key:^+k", "wait:300"]


def save_run(term_line):
    return ["key:^s", "wait:1300", "key:{HOME}", "wait:150", "termfocus", "wait:500"]


SOURCE_V1 = """class Source:
    def __init__(self, name, path, separator=","):
        self.name = name
        self.path = path
        self.separator = separator
"""

TRY_V1 = """from source import Source
orders = Source("orders", "data/orders.csv")
returns = Source("returns")
print(orders.name, returns.separator)
"""
TRY_V2 = """from source import Source
orders = Source("orders", "data/orders.csv")
returns = Source("returns", "data/returns.csv", ";")
print(orders.name, returns.separator)
"""

SOURCE_V3 = """import csv
from pathlib import Path
class Source:
    def __init__(self, name, path, separator=","):
        self.name = name
        self.path = path
        self.separator = separator
    def read(self):
        with Path(self.path).open(encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file, delimiter=self.separator))
"""

TRY_V3 = """from source import Source
orders = Source("orders", "data/orders.csv")
returns = Source("returns", "data/returns.csv", ";")
print(orders.name, len(orders.read()))
print(returns.name, len(returns.read()))
"""

SHARED_V1 = """class Source:
    encoding = "utf-8"
    def __init__(self, name):
        self.name = name
orders = Source("orders")
returns = Source("returns")
returns.encoding = "cp1256"
print(orders.encoding, returns.encoding, Source.encoding)
"""

SHARED_V2 = """class Source:
    rejected = []
    def __init__(self, name):
        self.name = name
orders = Source("orders")
returns = Source("returns")
orders.rejected.append("5")
print(returns.name, returns.rejected)
"""

SHARED_V3 = """class Source:
    def __init__(self, name):
        self.name = name
        self.rejected = []
orders = Source("orders")
returns = Source("returns")
orders.rejected.append("5")
print(returns.name, returns.rejected)
"""

GUARD_V1 = """class Source:
    def __init__(self, name):
        self.name = name
        self.skipped = 0
    def skip(self):
        self.skipped += 1
orders = Source("orders")
orders.skip()
orders.skipped = 0
print(orders.skipped)
"""

GUARD_V2 = """class Source:
    def __init__(self, name):
        self.name = name
        self._skipped = 0
    def skip(self):
        self._skipped += 1
    @property
    def skipped(self):
        return self._skipped
orders = Source("orders")
orders.skip()
orders.skipped = 0
print(orders.skipped)
"""

GUARD_V3 = """class Source:
    def __init__(self, name):
        self.name = name
        self._skipped = 0
    def skip(self):
        self._skipped += 1
    @property
    def skipped(self):
        return self._skipped
orders = Source("orders")
orders.skip()
print(orders.skipped)
"""

SHELF = Path('assets/l10/shelf.py').read_text()
SHELF_FIX = SHELF.replace("class Shelf:\n    moves = []\n", "class Shelf:\n")
SHELF_FIX = SHELF_FIX.replace("        self._quantity = quantity\n",
                              "        self._quantity = quantity\n        self.moves = []\n")

beats = []

def rate(gui):
    """Typing rate for this page: fast enough that the typed footage lands inside its narration."""
    typed = sum(len(g[7:]) for g in gui if g.startswith('typeat:'))
    if not typed:
        return 110
    lines = sum(1 for g in gui if g.startswith('typeat:'))
    if typed >= 120:
        return 50
    if typed >= 60:
        return 70
    return 90


def beat(bid, page, audio, shell=(), gui=(), setup=(), after=None, expect=None, type_ms=None):
    beats.append({
        "id": bid, "page": page,
        "gui": list(gui), "lines": list(shell),
        "setup": list(setup),
        "verify": "", "expect": "",
        "expectLines": expect or [],
        "pad": round(audio + 0.6, 2),
        "typeMs": type_ms if type_ms else rate(gui),
        "fixtures": {},
        "afterSha": {k: sha(v) for k, v in (after or {}).items()},
    })


# cue 2 — make the project
beat("P02_MAKE_PROJECT", "02_make_project", AUDIO[2], gui=["termfocus"], shell=[
    "cd /c/course @600", "mkdir 10 @500", "cd 10 @500",
    "cp ../start_sources.py start_sources.py @500",
    "cp ../check_shelf.py check_shelf.py @500",
    "python start_sources.py @600", "cd shop-day @500", "ls @600"],
    expect=["/c/course", "/c/course/10", "Made : shop-day", "Data : made up",
            "/c/course/10/shop-day", "README.md", "config.toml", "data", "run_day.py", "scripts"])

# cue 3 — loose values
beat("P03_LOOSE_VALUES", "03_loose_values", AUDIO[3], gui=["termfocus"], shell=[
    "cat data/returns.csv @500", "cat scripts/loose.py @600", "python scripts/loose.py @600"],
    expect=["order;product;quantity", "order;product;quantity': '1;Rice 5 kg;1"])

# cue 4 — first class
beat("P04_FIRST_CLASS", "04_first_class", AUDIO[4] / 2, gui=["termfocus"], shell=["code . @600"])
gui, body = new_file("scripts/first.py", [
    "class Source:", "    pass", "orders = Source()", "returns = Source()",
    "orders.name = \"orders\"", "returns.name = \"returns\"",
    "print(orders.name, returns.name)", "print(orders is returns)"], 110)
beat("P04_FIRST_CLASS_B", "04_first_class", AUDIO[4] / 2,
     gui=["fitcode", "wait:900"] + gui, shell=["python scripts/first.py @600"],
     after={"scripts/first.py": body}, expect=["orders returns", "False"])

# cue 6 — write __init__
beat("P06_WRITE_INIT", "06_write_init", AUDIO[6] / 2, gui=["termfocus"], shell=["code . @600"])
gui, body = new_file("scripts/source.py", SOURCE_V1.rstrip("\n").split("\n"), 110)
beat("P06_WRITE_INIT_B", "06_write_init", AUDIO[6] / 2, gui=["fitcode", "wait:800"] + gui,
     after={"scripts/source.py": body})

# cue 7 — born ready
gui, body = new_file("scripts/try_source.py", TRY_V1.rstrip("\n").split("\n"), 110)
beat("P07_BORN_READY", "07_born_ready", AUDIO[7] / 2, gui=["open:scripts/source.py", "wait:900"] + gui,
     shell=["python scripts/try_source.py @600"], after={"scripts/try_source.py": body},
     expect=["TypeError: Source.__init__() missing 1 required positional argument: 'path'"])
beat("P07_BORN_READY_B", "07_born_ready", AUDIO[7] / 2,
     gui=["open:scripts/try_source.py", "wait:900"] + replace(3, 'returns = Source("returns", "data/returns.csv", ";")')
         + save_run("python scripts/try_source.py"),
     shell=["python scripts/try_source.py @600"], after={"scripts/try_source.py": TRY_V2},
     expect=["orders ;"])

# cue 9 — first method
beat("P09_FIRST_METHOD", "09_first_method", AUDIO[9],
     gui=["open:scripts/source.py", "wait:900"]
         + insert_before(1, "import csv") + insert_before(2, "from pathlib import Path")
         + insert_after(7, "    def read(self):")
         + insert_after(8, "        with Path(self.path).open(encoding=\"utf-8\", newline=\"\") as file:")
         + insert_after(9, "            return list(csv.DictReader(file, delimiter=self.separator))")
         + ["key:^s", "wait:1200", "open:scripts/try_source.py", "wait:900"]
         + replace(4, "print(orders.name, len(orders.read()))")
         + insert_after(4, "print(returns.name, len(returns.read()))")
         + save_run("python scripts/try_source.py"),
     shell=["python scripts/try_source.py @600"],
     after={"scripts/source.py": SOURCE_V3, "scripts/try_source.py": TRY_V3},
     expect=["orders 5", "returns 2"])

# cue 11 — one for all
gui, body = new_file("scripts/shared.py", SHARED_V1.rstrip("\n").split("\n"), 110)
beat("P11_ONE_FOR_ALL", "11_one_for_all", AUDIO[11], gui=["fitcode", "wait:800"] + gui,
     shell=["python scripts/shared.py @600"], after={"scripts/shared.py": body},
     expect=["utf-8 cp1256 utf-8"])

# cue 12 — shared list
beat("P12_SHARED_LIST", "12_shared_list", AUDIO[12] / 2,
     gui=["open:scripts/shared.py", "wait:900"] + replace(2, "    rejected = []")
         + replace(7, 'orders.rejected.append("5")') + replace(8, "print(returns.name, returns.rejected)")
         + save_run("python scripts/shared.py"),
     shell=["python scripts/shared.py @600"], after={"scripts/shared.py": SHARED_V2},
     expect=["returns ['5']"])
beat("P12_SHARED_LIST_B", "12_shared_list", AUDIO[12] / 2,
     # after deleting line 2, the kit's "new line 4" is a line inserted BEFORE the current line 4
     gui=["open:scripts/shared.py", "wait:900"] + delete_line(2) + insert_before(4, "        self.rejected = []")
         + save_run("python scripts/shared.py"),
     shell=["python scripts/shared.py @600"], after={"scripts/shared.py": SHARED_V3},
     expect=["returns []"])

# cue 14 — changed from outside
gui, body = new_file("scripts/guard.py", GUARD_V1.rstrip("\n").split("\n"), 110)
beat("P14_FROM_OUTSIDE", "14_from_outside", AUDIO[14], gui=["fitcode", "wait:800"] + gui,
     shell=["python scripts/guard.py @600"], after={"scripts/guard.py": body}, expect=["0"])

# cue 15 — one door
beat("P15_ONE_DOOR", "15_one_door", AUDIO[15],
     gui=["open:scripts/guard.py", "wait:900"]
         + replace(4, "        self._skipped = 0") + replace(6, "        self._skipped += 1")
         + insert_after(6, "    @property") + insert_after(7, "    def skipped(self):")
         + insert_after(8, "        return self._skipped")
         + save_run("python scripts/guard.py"),
     shell=["python scripts/guard.py @600"], after={"scripts/guard.py": GUARD_V2},
     expect=["AttributeError: property 'skipped' of 'Source' object has no setter"])
beat("P15_ONE_DOOR_B", "15_one_door", AUDIO[15] / 2,
     gui=["open:scripts/guard.py", "wait:900"] + delete_line(12) + save_run("python scripts/guard.py"),
     shell=["python scripts/guard.py @600"], after={"scripts/guard.py": GUARD_V3}, expect=["1"])

# cue 19 — check the shelf (shelf.py is staged off camera, as the kit says)
beat("P19_CHECK_SHELF", "19_check_shelf", AUDIO[19] / 2,
     setup=["cp %s/assets/l10/shelf.py /c/course/10/shop-day/scripts/shelf.py" % REPO,
            "ls -l /c/course/10/shop-day/scripts/shelf.py"],
     gui=["termfocus"], shell=["cat scripts/shelf.py @600", "python ../check_shelf.py @700"],
     expect=["moves = []", "WRONG    shelf.py", "NOT READY: shelf.py"])
beat("P19_CHECK_SHELF_B", "19_check_shelf", AUDIO[19] / 2,
     gui=["open:scripts/shelf.py", "wait:900"] + delete_line(2) + insert_after(4, "        self.moves = []")
         + save_run("python ../check_shelf.py"),
     shell=["python ../check_shelf.py @700"], after={"scripts/shelf.py": SHELF_FIX},
     expect=["OK       shelf.py", "READY"])

# cue 1 — the shot on the finished project (kit: record this last, before part two)
beat("P01_OPEN_OBJECTS", "01_open_objects", AUDIO[1], gui=["termfocus"],
     shell=["cat scripts/try_source.py @600", "python scripts/try_source.py @600"],
     expect=["from source import Source", "orders 5", "returns 2"])

bs = {
    "lecture": 10,
    "session": "l10-p1",
    "cwd": "/c/course",
    "prestage": [
        "rm -rf /c/Users/runneradmin/.vscode/extensions/github.copilot-* /c/Users/runneradmin/.vscode/extensions/github.copilot-chat-*",
        "mkdir -p /c/Users/runneradmin/AppData/Roaming/Code/User",
        "cp %s/assets/l5p2/settings.json /c/Users/runneradmin/AppData/Roaming/Code/User/settings.json" % REPO,
        "mkdir -p /c/course",
        "cp %s/assets/l10/start_sources.py /c/course/start_sources.py" % REPO,
        "cp %s/assets/l10/check_shelf.py /c/course/check_shelf.py" % REPO,
        "ls /c/course",
    ],
    "beats": beats,
    "declares": {
        "P02_MAKE_PROJECT": [
            "/c/course/10/shop-day/data/orders.csv",
            "/c/course/10/shop-day/data/returns.csv",
            "/c/course/10/shop-day/data/web.jsonl",
            "/c/course/10/shop-day/scripts/loose.py",
            "/c/course/10/shop-day/config.toml",
            "/c/course/10/shop-day/run_day.py",
            "/c/course/10/shop-day/README.md",
        ],
        "P19_CHECK_SHELF": ["/c/course/10/shop-day/scripts/shelf.py"],
    },
}
out = Path('out/BEATSET-L10.json')
out.write_text(json.dumps(bs, indent=2, ensure_ascii=False) + "\n", encoding='utf-8')
print("beats", len(beats), "->", out)
for b in beats:
    print(" ", b["id"], b["page"], "gui", len(b["gui"]), "sha", list(b["afterSha"]))
