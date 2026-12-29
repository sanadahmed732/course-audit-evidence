# Checks the extractor of lecture thirty-two. Run it from inside shop-courier, with the environment of the project on:
#   python ../check_courier.py --part 1
#   python ../check_courier.py --part 2
# It opens a courier of its own, on a free port of this computer, with claims of its own and a fake token of its own.
# It runs YOUR claims.py, client.py and landing.py in a new folder, which it removes at the end. It never touches your landing or your marks.json.
# In that folder nobody really waits: a wait of 4 seconds is written down, and it takes a moment.
# Screen output is ASCII only.
import argparse
import csv
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

TOKEN = "fake-token-of-the-checker"
not_ready = []
ERRORS = {"400 one value in the question is wrong": "stop", "401 the token is wrong": "stop", "403 the token may not read this": "stop", "404 no such address": "stop",
          "429 too many questions": "again", "500 something broke on their side": "again", "503 busy": "again", "no answer before the timeout": "again"}
WHY = {"stop": "The same question gets the same answer. Somebody has to repair the question first", "again": "Nothing is wrong with the question. It can work a moment later"}
# Runs claims.py, and writes down each wait in place of waiting.
RUNNER = """import runpy, sys, time
real = time.sleep
def short(seconds):
    with open("waits.txt", "a") as file:
        file.write(f"{seconds}\\n")
    real(min(seconds, 0.02))
time.sleep = short
sys.path.insert(0, ".")
runpy.run_path("claims.py", run_name="__main__")
"""


class Problem(Exception):
    pass


def claim(number, day, hour, status="open"):
    return {"claim_id": number, "shipment_id": 900 + number, "reason": "late", "status": status, "amount": 10 + number, "changed_at": f"2031-01-{day:02}T{hour:02}:{number % 60:02}:00Z"}


class Courier(BaseHTTPRequestHandler):
    """/v1/claims, as API.md describes it."""
    rows, asked, faults, token = {}, [], {}, TOKEN
    protocol_version = "HTTP/1.1"

    def log_message(self, *words):
        pass

    def answer(self, status, data, **headers):
        body = json.dumps(data).encode("ascii")
        try:
            self.send_response(status)
            for name, value in {"Content-Type": "application/json", "Content-Length": str(len(body)), **headers}.items():
                self.send_header(name.replace("_", "-"), value)
            self.end_headers()
            self.wfile.write(body)
        except ConnectionError:
            pass

    def do_GET(self):
        parts = urlsplit(self.path)
        words = dict(parse_qsl(parts.query))
        cls = Courier
        after = words.get("after_id", "0")
        cls.asked.append((parts.path, words, self.path))
        if self.headers.get("Authorization") != "Bearer " + cls.token:
            return self.answer(401, {"error": "who are you?"})
        if parts.path != "/v1/claims":
            return self.answer(404, {"error": "no such address"})
        try:
            limit, start = int(words.get("limit", 50)), int(after)
        except ValueError:
            return self.answer(400, {"error": "one value in the question is wrong"})
        if not 1 <= limit <= 50:
            return self.answer(400, {"error": "limit is 1 to 50"})
        rest = [row for number, row in sorted(cls.rows.items()) if number > start and row["changed_at"] >= words.get("changed_since", "")]
        place = "first" if start == 0 else "later"
        fault = cls.faults.get(place)
        if fault and (fault[1] is None or fault[1] > 0):
            if fault[1]:
                fault[1] -= 1
            if fault[0] == "slow":
                time.sleep(4)
            else:
                return self.answer(fault[0], {"error": "not now"}, **({"Retry_After": "7"} if fault[0] == 429 else {}))
        self.answer(200, {"data": [row for row in rest[:limit] if not 60 <= row["claim_id"] <= 78], "more": len(rest) > limit})


def show(name, problems):
    print(f"{'WRONG' if problems else 'OK':<8} {name}", flush=True)
    for line in problems:
        print("         " + str(line).encode("ascii", "backslashreplace").decode()[:140], flush=True)
    if problems:
        not_ready.append(name)


def finish():
    if not_ready:
        print("NOT READY: " + ", ".join(not_ready))
        sys.exit(1)
    print("READY")
    sys.exit()


def text_of(name):
    if not Path(name).exists():
        raise Problem("There is no such file here")
    return Path(name).read_text(encoding="utf-8-sig", errors="replace")


def look_errors():
    rows = [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(text_of("errors.csv"))) if any(cell.strip() for cell in row)]
    if not rows or rows[0] != ["what", "then"]:
        raise Problem("Expected : what,then in the first line")
    said = {}
    for row in rows[1:]:
        if len(row) != 2 or row[0] not in ERRORS or row[0] in said:
            raise Problem(f"{row[0]}: Expected each line of the list once, and 2 columns")
        said[row[0]] = row[1].lower()
    problems = []
    for what, right in ERRORS.items():
        if said.get(what) not in WHY:
            problems.append(f"{what}: Expected again or stop. Found {said.get(what) or '(nothing)'}")
        elif said[what] != right:
            problems += [f"{what}: it is not {said[what]}", WHY[right]]
    return problems[:6]


class House:
    """A copy of the project, with the checker's courier in config.json."""

    def __init__(self, port):
        self.place = Path(tempfile.mkdtemp(prefix="check_courier_"))
        for name in ("claims.py", "client.py", "landing.py"):
            text_of(name)
            shutil.copy(name, self.place / name)
        (self.place / "config.json").write_text(json.dumps({"address": f"http://127.0.0.1:{port}", "timeout": 1}), encoding="ascii")
        (self.place / "runner.py").write_text(RUNNER, encoding="ascii")

    def run(self, token=TOKEN):
        Courier.asked = []
        (self.place / "waits.txt").write_text("")
        env = os.environ | {"COURIER_TOKEN": token, "NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1", "PYTHONDONTWRITEBYTECODE": "1"}
        try:
            done = subprocess.run([sys.executable, "runner.py"], cwd=self.place, env=env, capture_output=True, encoding="utf-8", errors="replace", timeout=40)
        except subprocess.TimeoutExpired:
            if len(Courier.asked) > 12:
                raise Problem(f"It asked {len(Courier.asked)} times, and it was still asking. It has to give up at some point")
            raise Problem("It was still running after 40 seconds")
        self.screen = done.stdout + done.stderr
        if token in self.screen or any(token in one.read_text(encoding="utf-8", errors="replace") for one in self.place.rglob("*") if one.is_file()):
            raise Problem("The token is on the screen or in a file. It stays in the window only")
        if any(token in path for _, _, path in Courier.asked):
            raise Problem("The token is in the address, and an address is written in many logs. It goes in a header")
        return done.returncode

    def last(self):
        """What the program said at the end, with no folder of this computer in it."""
        lines = [line.strip() for line in self.screen.splitlines() if line.strip()] or ["(nothing on the screen)"]
        line = re.sub(r"http://127\.0\.0\.1:\d+", "the courier", lines[-1])
        return re.sub(r"([A-Za-z]:[\\/]|/(tmp|var|home)/)[^'\"]*", "(a folder)", line)

    def waits(self):
        return [float(line) for line in (self.place / "waits.txt").read_text().split()]

    def files(self):
        return sorted((self.place / "landing").glob("claims_*.jsonl")) if (self.place / "landing").exists() else []

    def rows(self, file):
        try:
            return [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()]
        except ValueError:
            raise Problem(f"landing/{file.name}: Expected one JSON object in each line")

    def newest(self):
        """The last version of each claim, over all the files."""
        found = {}
        for file in self.files():
            for row in self.rows(file):
                if row["claim_id"] not in found or row["changed_at"] >= found[row["claim_id"]]["changed_at"]:
                    found[row["claim_id"]] = row
        return found

    def mark(self):
        file = self.place / "marks.json"
        return json.loads(file.read_text(encoding="utf-8")).get("claims") if file.exists() else None


def visible():
    return {number: row for number, row in Courier.rows.items() if not 60 <= number <= 78}


def compare(house):
    ours, theirs = house.newest(), visible()
    missing = sorted(theirs.keys() - ours.keys())
    if missing:
        first = f"Expected {len(theirs)} claims. Found {len(ours)}. Missing: {', '.join(map(str, missing[:4]))}{' and more' if len(missing) > 4 else ''}"
        raise Problem(first)
    for number, row in theirs.items():
        if ours[number] != row:
            raise Problem(f"claim {number}: Expected it exactly as it came: {row['status']}, {row['changed_at']}. Found {ours[number].get('status')}, {ours[number].get('changed_at')}")


def ran(house, code):
    if code:
        raise Problem(f"It stopped: {house.last()}")
    if not Courier.asked:
        raise Problem("It asked the courier nothing")


def start_rows():
    Courier.rows = {number: claim(number, 2 + number % 9, number % 24, "paid" if number % 3 else "open") for number in range(1, 139)}
    Courier.faults, Courier.token = {}, TOKEN


def play_one(house):
    """Part one: everything, in a calm hour."""
    start_rows()
    ran(house, house.run())
    files = house.files()
    if [file.name for file in files] != ["claims_start.jsonl"]:
        raise Problem('Expected landing/claims_start.jsonl, from save("claims", None, claims). Found ' + (", ".join(file.name for file in files) or "no file"))
    pages = [int(words.get("after_id", 0)) for _, words, _ in Courier.asked]
    try:
        compare(house)
    except Problem as problem:
        if len(pages) == 2 and "Missing" in str(problem):
            raise Problem(f"{problem}\nPage 2 is short, and it is not the last one. Only more says that there is another page")
        if len(pages) == 1 and "Missing" in str(problem):
            raise Problem(f"{problem}\nIt asked for one page only")
        raise
    if len(house.rows(files[0])) != len(visible()):
        raise Problem(f"Expected {len(visible())} lines. Found {len(house.rows(files[0]))}: some claims are there twice")
    if len(pages) > 3:
        raise Problem(f"Expected 3 questions. Found {len(pages)}")


def nights(house):
    start_rows()
    title = "Night 1, the first one, at a busy hour"
    try:
        Courier.faults = {"first": [503, 1], "later": [429, 1]}
        ran(house, house.run())
        compare(house)
        if 7 not in house.waits() and max(house.waits(), default=0) < 7:
            raise Problem(f"429 said Retry-After: 7. The longest wait was {max(house.waits(), default=0):g} seconds")
        newest = max(row["changed_at"] for row in visible().values())
        if house.mark() != newest:
            raise Problem(f"The mark of claims: Expected {newest}. Found {house.mark() or '(nothing)'}\nIt is the largest changed_at that came, and the claims are not in that order")
        title = "Night 2, new claims, and old ones that were paid. One answer is very slow"
        for number in (3, 50, 120):
            Courier.rows[number] = claim(number, 12, 9, "paid")
        Courier.rows |= {number: claim(number, 12, 11) for number in range(139, 145)}
        Courier.faults = {"first": ["slow", 1]}
        mark = house.mark()
        ran(house, house.run())
        since = {words.get("changed_since") for _, words, _ in Courier.asked}
        if since != {mark}:
            raise Problem(f"changed_since: Expected {mark} in each question. Found {', '.join(str(one or '(nothing)') for one in sorted(since, key=str))}")
        if len(Courier.asked) < 2:
            raise Problem("One answer took 4 seconds, and your program sat and waited for it. A question needs a timeout")
        compare(house)
        title = "Night 3, a big one, and it breaks after the first page"
        Courier.rows |= {number: claim(number, 13 if number > 200 else 14, 8) for number in range(150, 240)}
        Courier.faults = {"later": [500, None]}
        mark = house.mark()
        if house.run() == 0:
            raise Problem("Expected : it stops, and exit is not 0. Found : it finished, and nobody will know")
        if len(Courier.asked) > 12:
            raise Problem(f"It asked {len(Courier.asked)} times. It has to give up at some point")
        if len(Courier.asked) < 4:
            raise Problem("500 can be over in a moment. It has to try again more than once before it stops")
        if house.mark() != mark:
            raise Problem(f"The mark moved to {house.mark()}, and the night broke\nWhat was on the next pages is older than that, so nobody ever asks for it again")
        title = "Night 4, the courier is well again"
        Courier.faults = {}
        ran(house, house.run())
        compare(house)
        title = "Night 5, and nothing is new"
        mark, before = house.mark(), len(house.newest())
        ran(house, house.run())
        if house.mark() != mark:
            raise Problem(f"The mark: Expected {mark}. Found {house.mark()}")
        for number in [number for number, row in Courier.rows.items() if row["changed_at"] >= mark]:
            del Courier.rows[number]
        ran(house, house.run())
        if house.mark() != mark or len(house.newest()) != before:
            raise Problem("Not one line came, so nothing may change")
        title = "Night 6, somebody changed the token"
        Courier.token = "another-one"
        if house.run() == 0:
            raise Problem("401, and your program says that everything is fine")
        if len(Courier.asked) > 1:
            raise Problem(f"401, and it asked {len(Courier.asked)} times. The same wrong token never works a moment later")
    except Problem as problem:
        raise Problem(f"{title}\n{problem}")


def play(what):
    server = ThreadingHTTPServer(("127.0.0.1", 0), Courier)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    house = None
    try:
        house = House(server.server_address[1])
        what(house)
        return []
    except Problem as problem:
        return str(problem).splitlines()
    finally:
        server.shutdown()
        if house:
            shutil.rmtree(house.place, ignore_errors=True)


def saved():
    if not Path(".git").exists():
        return ["There is no Git repository here"]

    def git(*words):
        return subprocess.run(["git", *words], capture_output=True, encoding="utf-8", errors="replace").stdout.splitlines()

    if "courier.env" in git("log", "--all", "--name-only", "--format="):
        return ["courier.env is in the history of Git, and it holds the token"]
    names = [one[3:].strip('"') for one in git("status", "--porcelain", "--untracked-files=all")]
    return ["Not committed : " + ", ".join(names[:6])] if names else []


reader = argparse.ArgumentParser(prog="check_courier.py", description="Check the extractor of lecture thirty-two")
reader.add_argument("--part", type=int, choices=(1, 2), required=True, help="the part of the lecture")
part = reader.parse_args().part

if not Path("TASK.md").exists() or not Path("courier_api.py").exists():
    print("NOT READY: this is not shop-courier. Check pwd.")
    sys.exit(1)
if not importlib.util.find_spec("requests"):
    print("NOT READY: this Python has no requests. Type source .venv/Scripts/activate, then ask again.")
    sys.exit(1)
if part == 1:
    show("claims.py", play(play_one))
else:
    try:
        show("errors.csv", look_errors())
    except Problem as problem:
        show("errors.csv", [problem])
    print("         six nights with claims.py. Wait a little", flush=True)
    show("claims.py", play(nights))
show("Git", saved())
finish()
