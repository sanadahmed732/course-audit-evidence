"""Builds out/BEATSET-L10P2.json (lecture 10, part two) from the kit's cue list.
Same rules as part one: the kit's lines character for character, afterSha from the exact text,
setup off camera for anything the kit says is staged before recording."""
import hashlib, json, sys
from pathlib import Path

sys.path.insert(0, 'build')
REPO = '/d/a/course-audit-evidence/course-audit-evidence'
AUDIO = {"P01": 14.68, "P02": 14.00, "P03": 16.28, "P04": 16.44, "P05": 15.48, "P06": 15.76,
         "P07": 19.56, "P08": 16.80, "P09": 16.04, "P10": 16.20, "P11": 16.20, "P12": 13.64,
         "P13": 16.76, "P14": 19.16, "P15": 16.20, "P16": 13.92, "P17": 15.60, "P18": 19.32,
         "P19": 14.24, "P20": 15.52, "P21": 17.88, "P22": 18.72, "P23": 18.36, "P24": 16.12,
         "P25": 14.80, "P26": 15.08}


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def new_file(path, lines):
    body = "\n".join(lines) + "\n"
    return (["key:^n", "wait:700", "save:" + path, "wait:1600", "typeat:" + body,
             "key:^s", "wait:1400", "wait:150", "key:{HOME}", "wait:150",
             "termfocus", "wait:500"], body)


def goto(n):
    return ["key:^g", "wait:400", "typeat:%d" % n, "wait:300", "key:{ENTER}", "wait:300"]


def replace(n, text):
    # VS Code's Home goes to the first non-space character, so a single Home leaves an indented
    # line's leading spaces in place and the typed line keeps them (P12 shipped "        rejected
    # = []" instead of four spaces). Two Homes put the caret at column 0.
    return goto(n) + ["key:{HOME}", "wait:150", "key:{HOME}", "wait:150", "key:+{END}",
                      "wait:200", "typeat:" + text, "wait:300"]


def insert_after(n, text):
    return goto(n) + ["key:{END}", "wait:200", "key:{ENTER}", "wait:400", "typeat:" + text, "wait:300"]


def insert_before(n, text):
    return goto(n) + ["key:{HOME}", "wait:200", "key:{ENTER}", "wait:400", "key:{UP}", "wait:150",
                      "typeat:" + text, "wait:300"]


def delete_line(n):
    return goto(n) + ["key:^+k", "wait:300"]


SAVE = ["key:^s", "wait:1300", "key:{HOME}", "wait:150", "termfocus", "wait:500"]

COMPOSE_V1 = """from source import Source
class PipelineConfig:
    def __init__(self, name, sources):
        self.name = name
        self.sources = sources
orders = Source("orders", "data/orders.csv")
returns = Source("returns", "data/returns.csv", ";")
day = PipelineConfig("shop day", [orders, returns])
for source in day.sources:
    print(source.name, len(source.read()))
"""

COMPOSE_V2 = """from source import Source
from jsonl_source import JsonlSource
class PipelineConfig:
    def __init__(self, name, sources):
        self.name = name
        self.sources = sources
orders = Source("orders", "data/orders.csv")
returns = Source("returns", "data/returns.csv", ";")
web = JsonlSource("web", "data/web.jsonl")
day = PipelineConfig("shop day", [orders, returns, web])
for source in day.sources:
    print(source.name, len(source.read()))
"""

JSONL = """import json
from pathlib import Path
from source import Source
class JsonlSource(Source):
    def read(self):
        with Path(self.path).open(encoding="utf-8") as file:
            return [json.loads(line) for line in file]
"""

WRONG = """from source import Source
class PipelineConfig(Source):
    def __init__(self, name, path, limit):
        super().__init__(name, path)
        self.limit = limit
config = PipelineConfig("shop day", "data/orders.csv", 100)
print(len(config.read()))
print(isinstance(config, Source))
"""

PLAIN = """class Config:
    def __init__(self, path, limit):
        self.path = path
        self.limit = limit
one = Config("data/orders.csv", 100)
two = Config("data/orders.csv", 100)
print(one)
print(one == two)
"""

SHORT = """from dataclasses import dataclass
@dataclass
class Config:
    path: str
    limit: int = 100
one = Config("data/orders.csv")
two = Config("data/orders.csv")
print(one)
print(one == two)
"""

SHORT_MUT = SHORT + """one.limit = 5
print(one)
"""

SHORT_FROZEN = SHORT_MUT.replace("@dataclass\n", "@dataclass(frozen=True)\n")

SHORT_GUARD = """from dataclasses import dataclass
@dataclass(frozen=True)
class Config:
    path: str
    def __post_init__(self):
        if self.limit < 1:
            raise ValueError(f"limit must be 1 or more, not {self.limit}")
    limit: int = 100
one = Config("data/orders.csv")
two = Config("data/orders.csv", 0)
print(two)
"""

LISTS = """from dataclasses import dataclass, field
@dataclass
class Config:
    sources: list = []
day = Config()
night = Config()
day.sources.append("orders")
print(day.sources, night.sources)
"""

LISTS_FIX = LISTS.replace("    sources: list = []", "    sources: list = field(default_factory=list)")

SHOW = """import os
from dataclasses import dataclass, field
@dataclass
class Config:
    name: str
    token: str
print(Config("shop day", os.environ["SHOP_TOKEN"]))
"""

SHOW_FIX = SHOW.replace("    token: str\n", "    token: str = field(repr=False)\n")

beats = []


def rate(gui):
    typed = sum(len(g[7:]) for g in gui if g.startswith('typeat:'))
    if not typed:
        return 110
    if typed >= 120:
        return 50
    if typed >= 60:
        return 70
    return 90


def beat(bid, page, audio, shell=(), gui=(), setup=(), after=None, expect=None):
    beats.append({"id": bid, "page": page, "gui": list(gui), "lines": list(shell),
                  "setup": list(setup), "verify": "", "expect": "", "expectLines": expect or [],
                  "pad": round(audio + 0.6, 2), "typeMs": rate(gui),
                  "fixtures": {}, "afterSha": {k: sha(v) for k, v in (after or {}).items()}})


# P02 — config has sources
beat("P02_CONFIG_HAS", "10-P02_config_has", AUDIO["P02"],
     shell=["cp scripts/try_source.py scripts/compose.py @600"],
     gui=["termfocus"]
         + insert_before(2, "class PipelineConfig:") + insert_after(2, "    def __init__(self, name, sources):")
         + insert_after(3, "        self.name = name") + insert_after(4, "        self.sources = sources")
         + replace(8, 'day = PipelineConfig("shop day", [orders, returns])')
         + replace(9, "for source in day.sources:") + insert_after(9, "    print(source.name, len(source.read()))")
         + ["key:^s", "wait:1300", "key:{HOME}", "wait:150", "termfocus", "wait:500"],
     after={"scripts/compose.py": COMPOSE_V1},
     expect=["orders 5", "returns 2"])

# P04 — a new kind, only read() written
gui, body = new_file("scripts/jsonl_source.py", JSONL.rstrip("\n").split("\n"))
beat("P04_NEW_KIND", "10-P04_new_kind", AUDIO["P04"], gui=["fitcode", "wait:800"] + gui,
     after={"scripts/jsonl_source.py": body})

# P05 — same loop, third source
beat("P05_SAME_LOOP", "10-P05_same_loop", AUDIO["P05"],
     gui=["open:scripts/compose.py", "wait:900"]
         + insert_before(2, "from jsonl_source import JsonlSource")
         + replace(9, 'web = JsonlSource("web", "data/web.jsonl")')
         + insert_after(9, 'day = PipelineConfig("shop day", [orders, returns, web])')
         + SAVE,
     shell=["python scripts/compose.py @600"], after={"scripts/compose.py": COMPOSE_V2},
     expect=["orders 5", "returns 2", "web 3"])

# P07 — the wrong parent
gui, body = new_file("scripts/wrong.py", WRONG.rstrip("\n").split("\n"))
beat("P07_WRONG_PARENT", "10-P07_wrong_parent", AUDIO["P07"], gui=["fitcode", "wait:800"] + gui,
     shell=["python scripts/wrong.py @600"], after={"scripts/wrong.py": body}, expect=["5", "True"])

# P10 — a plain config
gui, body = new_file("scripts/plain.py", PLAIN.rstrip("\n").split("\n"))
beat("P10_PLAIN_CONFIG", "10-P10_plain_config", AUDIO["P10"], gui=["fitcode", "wait:800"] + gui,
     shell=["python scripts/plain.py @600"], after={"scripts/plain.py": body},
     expect=["<__main__.Config object at 0x", "False"])

# P11 — the short config
gui, body = new_file("scripts/short.py", SHORT.rstrip("\n").split("\n"))
beat("P11_SHORT_CONFIG", "10-P11_short_config", AUDIO["P11"], gui=["fitcode", "wait:800"] + gui,
     shell=["python scripts/short.py @600"], after={"scripts/short.py": body},
     expect=["Config(path='data/orders.csv', limit=100)", "True"])

# P13 — frozen
beat("P13_FROZEN", "10-P13_frozen", AUDIO["P13"] / 2,
     gui=["open:scripts/short.py", "wait:900"] + insert_after(9, "one.limit = 5")
         + insert_after(10, "print(one)") + SAVE,
     shell=["python scripts/short.py @600"], after={"scripts/short.py": SHORT_MUT},
     expect=["Config(path='data/orders.csv', limit=5)"])
beat("P13_FROZEN_B", "10-P13_frozen", AUDIO["P13"] / 2,
     gui=["open:scripts/short.py", "wait:900"] + replace(2, "@dataclass(frozen=True)") + SAVE,
     shell=["python scripts/short.py @600"], after={"scripts/short.py": SHORT_FROZEN},
     expect=["dataclasses.FrozenInstanceError: cannot assign to field 'limit'"])
beat("P13_FROZEN_C", "10-P13_frozen", 0.1,
     gui=["open:scripts/short.py", "wait:900"] + delete_line(11) + delete_line(10) + SAVE,
     after={"scripts/short.py": SHORT})

# P14 — a guard after the constructor
beat("P14_GUARD", "10-P14_guard", AUDIO["P14"] / 2,
     gui=["open:scripts/short.py", "wait:900"] + replace(7, 'two = Config("data/orders.csv", 0)')
         + replace(8, "print(two)") + SAVE,
     shell=["python scripts/short.py @600"], after={"scripts/short.py": SHORT_FROZEN.replace(
         'two = Config("data/orders.csv")', 'two = Config("data/orders.csv", 0)').replace(
         "print(one == two)", "print(two)")},
     expect=["Config(path='data/orders.csv', limit=0)", "False"])
beat("P14_GUARD_B", "10-P14_guard", AUDIO["P14"] / 2,
     gui=["open:scripts/short.py", "wait:900"] + insert_after(5, "    def __post_init__(self):")
         + insert_after(6, "        if self.limit < 1:")
         + insert_after(7, '            raise ValueError(f"limit must be 1 or more, not {self.limit}")')
         + SAVE,
     shell=["python scripts/short.py @600"], after={"scripts/short.py": SHORT_GUARD},
     expect=["ValueError: limit must be 1 or more, not 0"])

# P15 — a list of its own
gui, body = new_file("scripts/lists.py", LISTS.rstrip("\n").split("\n"))
beat("P15_OWN_LIST", "10-P15_own_list", AUDIO["P15"] / 2, gui=["fitcode", "wait:800"] + gui,
     shell=["python scripts/lists.py @600"], after={"scripts/lists.py": body},
     expect=["ValueError: mutable default <class 'list'> for field sources is not allowed: use default_factory"])
beat("P15_OWN_LIST_B", "10-P15_own_list", AUDIO["P15"] / 2,
     gui=["open:scripts/lists.py", "wait:900"]
         + replace(4, "    sources: list = field(default_factory=list)") + SAVE,
     shell=["python scripts/lists.py @600"], after={"scripts/lists.py": LISTS_FIX},
     expect=["['orders'] []"])

# P16 — the token in the environment
beat("P16_SET_TOKEN", "10-P16_set_token", AUDIO["P16"], gui=["termfocus"],
     shell=["read -rs SHOP_TOKEN @600", "fake-token-not-real @800", "export SHOP_TOKEN @500"],
     expect=[])

# P17 — the token shown, then hidden
gui, body = new_file("scripts/show_config.py", SHOW.rstrip("\n").split("\n"))
beat("P17_TOKEN_SHOWN", "10-P17_token_shown", AUDIO["P17"] / 2, gui=["fitcode", "wait:800"] + gui,
     shell=["python scripts/show_config.py @600"], after={"scripts/show_config.py": body},
     expect=["token='fake-token-not-real'"])
beat("P17_TOKEN_SHOWN_B", "10-P17_token_shown", AUDIO["P17"] / 2,
     gui=["open:scripts/show_config.py", "wait:900"]
         + replace(6, "    token: str = field(repr=False)") + SAVE,
     shell=["python scripts/show_config.py @600"], after={"scripts/show_config.py": SHOW_FIX},
     expect=["Config(name='shop day')"])

# P20 — the task
beat("P20_THE_TASK", "10-P20_the_task", AUDIO["P20"], gui=["termfocus"],
     shell=["python run_day.py @600", "cat run_day.py @700", "cat README.md @700"],
     expect=["ModuleNotFoundError: No module named 'pipeline'"])

PIPELINE_FIXED = Path('assets/l10/camera_pipeline.py').read_text()
PIPELINE_FIXED = PIPELINE_FIXED.split(chr(39)*3)[1]
PIPELINE_FIXED = PIPELINE_FIXED.replace('@dataclass\nclass PipelineConfig',
                                      '@dataclass(frozen=True)\nclass PipelineConfig')
PIPELINE_FIXED = PIPELINE_FIXED.replace('    token: str\n', '    token: str = field(repr=False)\n')

# P23 — check the pipeline (pipeline.py staged off camera by camera_pipeline.py)
beat("P23_CHECK_PIPELINE", "10-P23_check_pipeline", AUDIO["P23"],
     setup=["cp %s/assets/l10/check_pipeline.py /c/course/10/check_pipeline.py" % REPO,
            "cp %s/assets/l10/camera_pipeline.py /c/course/10/camera_pipeline.py" % REPO,
            "cd /c/course/10/shop-day && python ../camera_pipeline.py",
            "ls -l /c/course/10/shop-day/pipeline.py"],
     gui=["termfocus"],
     shell=["cp ../check_pipeline.py check_pipeline.py @600", "python run_day.py @700",
            "python ../check_pipeline.py @600"],
     expect=["token='fake-token-not-real'", "WRONG    no changes", "WRONG    the token",
             "NOT READY: no changes, the token"])

# P24 — check ready
beat("P24_CHECK_READY", "10-P24_check_ready", AUDIO["P24"],
     gui=["open:pipeline.py", "wait:900"]
         + replace(22, "    token: str = field(repr=False)")
         + replace(18, "@dataclass(frozen=True)") + SAVE,
     shell=["python ../check_pipeline.py @600", "python run_day.py @700"],
     after={"pipeline.py": PIPELINE_FIXED},
     expect=["READY", "orders : 5 rows, 4 good", "returns : 2 rows, 2 good"])



# P01 — the shot on the finished project (kit: record this last)
beat("P01_OPEN_DAY", "10-P01_open_day", AUDIO["P01"], gui=["termfocus"],
     shell=["cat config.toml @600", "python run_day.py @600"],
     expect=["[[sources]]", "PipelineConfig(name='shop day'", "orders : 5 rows, 4 good"])

state = Path('assets/l10/part1_state')
state.mkdir(parents=True, exist_ok=True)
FILES = {"first.py": None, "source.py": None, "try_source.py": None, "shared.py": None,
         "guard.py": None, "shelf.py": None}
# the exact part-one end state, taken from the part-one generator's constants
sys.argv = ['x']
import importlib.util
spec = importlib.util.spec_from_file_location('p1', 'build/mk_l10_part1.py')
p1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p1)
for name, text in {"source.py": p1.SOURCE_V3, "try_source.py": p1.TRY_V3,
                   "shared.py": p1.SHARED_V3, "guard.py": p1.GUARD_V3,
                   "shelf.py": p1.SHELF_FIX,
                   "first.py": "class Source:\n    pass\norders = Source()\nreturns = Source()\n"
                               "orders.name = \"orders\"\nreturns.name = \"returns\"\n"
                               "print(orders.name, returns.name)\nprint(orders is returns)\n"}.items():
    (state / name).write_text(text, encoding='utf-8', newline='\n')

prestage = [
    "rm -rf /c/Users/runneradmin/.vscode/extensions/github.copilot-* /c/Users/runneradmin/.vscode/extensions/github.copilot-chat-*",
    "mkdir -p /c/Users/runneradmin/AppData/Roaming/Code/User",
    "cp %s/assets/l5p2/settings.json /c/Users/runneradmin/AppData/Roaming/Code/User/settings.json" % REPO,
    "mkdir -p /c/course/10",
    "cp %s/assets/l10/start_sources.py /c/course/10/start_sources.py" % REPO,
    "cd /c/course/10 && python start_sources.py",
    "cp %s/assets/l10/part1_state/first.py /c/course/10/shop-day/scripts/first.py" % REPO,
    "cp %s/assets/l10/part1_state/source.py /c/course/10/shop-day/scripts/source.py" % REPO,
    "cp %s/assets/l10/part1_state/try_source.py /c/course/10/shop-day/scripts/try_source.py" % REPO,
    "cp %s/assets/l10/part1_state/shared.py /c/course/10/shop-day/scripts/shared.py" % REPO,
    "cp %s/assets/l10/part1_state/guard.py /c/course/10/shop-day/scripts/guard.py" % REPO,
    "cp %s/assets/l10/part1_state/shelf.py /c/course/10/shop-day/scripts/shelf.py" % REPO,
    "ls /c/course/10/shop-day/scripts",
]

bs = {"lecture": 10, "session": "l10-p2", "cwd": "/c/course/10/shop-day",
      "prestage": prestage,
      "beats": beats,
      "declares": {"P02_CONFIG_HAS": ["/c/course/10/shop-day/scripts/compose.py"],
                   "P23_CHECK_PIPELINE": ["/c/course/10/shop-day/pipeline.py"]}}
Path('out/BEATSET-L10P2.json').write_text(json.dumps(bs, indent=2, ensure_ascii=False) + "\n", encoding='utf-8')
print("beats", len(beats))
for b in beats:
    print(" ", b["id"], b["page"], "gui", len(b["gui"]), list(b["afterSha"]))
