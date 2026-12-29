# Makes the folder of lecture thirty-two: a practice courier company with an API, the ready parts of an extractor, and the task.
# It reads no folder of an earlier lecture, and it changes none. This lecture opens no database, so it does not need pg.env.
# Every file that you write in this lecture is made here, so your editor only has to open it and save it.
# All data is made up. The token in courier.env is a fake one, on purpose, and it works only with the practice courier on this computer.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

API_CODE = r'''# The practice courier company. It answers on this computer only: python courier_api.py
# You do not have to read this file. In real life the other company never shows it to you: you only get API.md.
# All data is made up. The token is a fake one, on purpose. Screen output is ASCII only.
import base64
import json
import math
import os
import sys
import threading
import time
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

PORT = 8032
TOKEN = "not-a-real-token"
NOW = Path(__file__).resolve().parent / "courier_now.json"
CITIES = ("Tanta", "Alex", "Cairo", "Zefta", "Banha")
REASONS = ("damaged", "late", "lost")
lock = threading.Lock()
now = {"day": 18, "mode": "calm"}
if NOW.exists():
    now.update(json.loads(NOW.read_text(encoding="ascii")))
broken = set()
window = {"start": 0.0, "asked": 0}


def text(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def make_shipments(day):
    rows = []
    for n in range(1, 731):
        made = datetime(2026, 12, 1, 6) + timedelta(minutes=34 * n)
        changed = made + timedelta(hours=n * 37 % 50, seconds=n % 60)
        if changed > datetime(2026, 12, 18, 19, 40):
            changed = made + timedelta(minutes=n % 30 + 1)
        status = "on the way" if n % 5 == 0 else "returned" if n % 23 == 0 else "delivered"
        rows.append({"shipment_id": 5000 + n, "order_id": 88000 + n * 3, "city": CITIES[n % 7 % 5], "status": status, "fee": 35 + n * 11 % 9 * 5, "updated_at": text(changed)})
    if day >= 19:
        waiting = [row for row in rows if row["status"] == "on the way"][:89]
        for n, row in enumerate(waiting):
            row.update(status="delivered", updated_at=text(datetime(2026, 12, 19, 7) + timedelta(minutes=8 * n, seconds=n)))
        for n in range(731, 772):
            rows.append({"shipment_id": 5000 + n, "order_id": 88000 + n * 3, "city": CITIES[n % 7 % 5], "status": "on the way", "fee": 35 + n * 11 % 9 * 5,
                         "updated_at": text(datetime(2026, 12, 19, 7, 4) + timedelta(minutes=18 * (n - 731)))})
    return sorted(rows, key=lambda row: (row["updated_at"], row["shipment_id"]))


def make_claims(day):
    rows = []
    for n in range(1, 139):
        changed = datetime(2026, 12, 2, 9) + timedelta(hours=n * 2 + n * 31 % 90, minutes=n % 60)
        rows.append({"claim_id": n, "shipment_id": 5001 + n * 5, "reason": REASONS[n % 3], "status": "open" if n % 4 == 0 else "paid", "amount": 40 + n * 13 % 200, "changed_at": text(changed)})
    if day >= 19:
        for n in (4, 48, 92, 128):
            rows[n - 1].update(status="paid", changed_at=text(datetime(2026, 12, 19, 8) + timedelta(minutes=n)))
        for n in range(139, 145):
            rows.append({"claim_id": n, "shipment_id": 5001 + n * 5, "reason": REASONS[n % 3], "status": "open", "amount": 40 + n * 13 % 200, "changed_at": text(datetime(2026, 12, 19, 12) + timedelta(minutes=n))})
    return rows


class Courier(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def version_string(self):
        return "Courier/1.0"

    def log_message(self, *words):
        """answer() prints one short line instead."""

    def answer(self, status, data, **headers):
        body = (json.dumps(data) + "\n").encode("ascii")
        print(f"{self.command} {self.path.encode('ascii', 'backslashreplace').decode()} -> {status}", flush=True)
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            for name, value in headers.items():
                self.send_header(name.replace("_", "-"), value)
            self.end_headers()
            self.wfile.write(body)
        except ConnectionError:
            print("The other side left before the answer", flush=True)

    def do_POST(self):
        mode = self.path.rpartition("/")[2]
        if self.path != "/practice/" + mode or mode not in ("calm", "busy", "down", "nextday", "firstday"):
            return self.answer(404, {"error": "no such address"})
        with lock:
            if mode in ("nextday", "firstday"):
                now["day"] = 19 if mode == "nextday" else 18
            else:
                now["mode"] = mode
            broken.clear()
            window.update(start=0.0, asked=0)
            NOW.write_text(json.dumps(now) + "\n", encoding="ascii")
        self.answer(200, now)

    def do_GET(self):
        parts = urlsplit(self.path)
        words = dict(parse_qsl(parts.query))
        with lock:
            if now["mode"] == "busy":
                if time.monotonic() - window["start"] >= 2:
                    window.update(start=time.monotonic(), asked=0)
                window["asked"] += 1
                if window["asked"] > 5:
                    left = max(1, math.ceil(window["start"] + 2 - time.monotonic()))
                    return self.answer(429, {"error": "too many questions"}, Retry_After=str(left))
        if self.headers.get("Authorization") != "Bearer " + TOKEN:
            return self.answer(401, {"error": "who are you? send your token"})
        if parts.path == "/v1/invoices":
            return self.answer(403, {"error": "your token may not read invoices"})
        shipments, claims = make_shipments(now["day"]), make_claims(now["day"])
        try:
            if parts.path == "/v1/summary":
                rows, stamp = (claims, "changed_at") if words.get("of") == "claims" else (shipments, "updated_at")
                rows = [row for row in rows if not 60 <= row.get("claim_id", 0) <= 78]
                self.answer(200, {"count": len(rows), "newest": max(row[stamp] for row in rows), "money": sum(row.get("fee", 0) + row.get("amount", 0) for row in rows)})
            elif parts.path == "/v1/shipments":
                self.shipments(shipments, words)
            elif parts.path == "/v1/claims":
                self.claims(claims, words)
            else:
                self.answer(404, {"error": "no such address"})
        except (ValueError, KeyError):
            self.answer(400, {"error": "one value in the question is wrong"})

    def fault(self, name, number):
        """A busy hour: page 3 fails once, and page 6 is very slow once. A bad night: every page after the first fails."""
        if number == 1:
            broken.difference_update({(name, 3), (name, 6)})
        if now["mode"] == "down" and number > 1:
            self.answer(500, {"error": "something broke on our side"})
            return True
        if now["mode"] != "busy" or number not in (3, 6) or (name, number) in broken:
            return False
        broken.add((name, number))
        if number == 3:
            self.answer(503, {"error": "busy, try again"})
            return True
        time.sleep(8)
        return False

    def shipments(self, rows, words):
        limit = int(words.get("limit", 100))
        if not 1 <= limit <= 100:
            raise ValueError
        since = words.get("updated_since", "")
        rows = [row for row in rows if row["updated_at"] >= since]
        place = tuple(base64.b64decode(words["cursor"], validate=True).decode("ascii").split("|")) if words.get("cursor") else ("", "0")
        if len(place) != 2:
            raise ValueError
        number = int(words["page"]) if "page" in words else 1 + sum((row["updated_at"], row["shipment_id"]) <= (place[0], int(place[1])) for row in rows) // limit
        if "moving" in words and number > 2:
            # Somebody changes a shipment of page 1 while we are reading: it goes to the end, and all the others move up by one.
            row = rows.pop(49)
            rows.append(row | {"status": "returned", "updated_at": "2026-12-18T19:59:00Z"})
        if self.fault("shipments", number):
            return
        if "page" in words:
            return self.answer(200, {"page": number, "pages": math.ceil(len(rows) / limit), "items": rows[(number - 1) * limit:number * limit]})
        rest = [row for row in rows if (row["updated_at"], row["shipment_id"]) > (place[0], int(place[1]))]
        items = rest[:limit]
        cursor = base64.b64encode(f"{items[-1]['updated_at']}|{items[-1]['shipment_id']}".encode()).decode() if len(rest) > limit else None
        self.answer(200, {"items": items, "next": cursor})

    def claims(self, rows, words):
        limit, after = int(words.get("limit", 50)), int(words.get("after_id", 0))
        if not 1 <= limit <= 50:
            raise ValueError
        rest = [row for row in rows if row["claim_id"] > after and row["changed_at"] >= words.get("changed_since", "")]
        if self.fault("claims", 1 + after // 50):
            return
        # Drafts are taken out after the page is cut, so a page can be short.
        self.answer(200, {"data": [row for row in rest[:limit] if not 60 <= row["claim_id"] <= 78], "more": len(rest) > limit})


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"


try:
    server = Server(("127.0.0.1", PORT), Courier)
except OSError:
    sys.exit(f"STOPPED  port {PORT} is busy. Is the courier running in another window?")
print(f"The courier answers on http://127.0.0.1:{PORT}  (day {now['day']}, {now['mode']}). Ctrl+C stops it", flush=True)
try:
    server.serve_forever()
except KeyboardInterrupt:
    print("The courier is closed")
'''

API_TEXT = """# The courier API, version 1

Address  http://127.0.0.1:8032
Token    in a header, with each question:  Authorization: Bearer YOUR-TOKEN

GET /v1/shipments       the oldest change comes first
  limit          1 to 100 lines in a page
  cursor         empty for the first page. After that, the next of the last answer
  updated_since  only shipments that changed at that time or after it
  The answer     {"items": [...], "next": "..."}   next is null on the last page

GET /v1/claims          the smallest claim_id comes first
  limit          1 to 50 lines in a page
  after_id       0 for the first page. After that, the last claim_id that you have
  changed_since  only claims that changed at that time or after it
  The answer     {"data": [...], "more": true}
  A page can hold fewer lines than you asked for, because we take drafts out.
  Only more says that there is another page.

Times are in UTC. At a busy hour you may ask 5 questions in 2 seconds.
After that you get 429, and Retry-After says how many seconds to wait.
"""

CLIENT = """# Asks the courier one question. The address is in config.json, and the token is in courier.env.
import json
import os
import sys
import time

import requests

with open("config.json", encoding="utf-8") as file:
    config = json.load(file)
if not os.environ.get("COURIER_TOKEN"):
    sys.exit("STOPPED  this window has no token: source courier.env")
HEADERS = {"Authorization": "Bearer " + os.environ["COURIER_TOKEN"]}
"""

LANDING = r'''# Keeps what came, as it came. One question gives one file, so the same question again replaces its own file and nothing else.
import json
from pathlib import Path

LANDING = Path("landing")
MARKS = Path("marks.json")


def save(name, since, rows):
    """Write all the rows, one JSON object in each line. The file gets its name only when it is complete."""
    LANDING.mkdir(exist_ok=True)
    file = LANDING / f"{name}_{(since or 'start').replace(':', '-')}.jsonl"
    part = file.with_suffix(".part")
    part.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="ascii", newline="\n")
    part.replace(file)
    print(f"saved     {len(rows):>4} lines in {file.as_posix()}")


def read_mark(name):
    """How far we have come, or None before the first load."""
    return json.loads(MARKS.read_text(encoding="ascii")).get(name) if MARKS.exists() else None


def write_mark(name, moment):
    marks = json.loads(MARKS.read_text(encoding="ascii")) if MARKS.exists() else {}
    marks[name] = moment
    MARKS.write_text(json.dumps(marks) + "\n", encoding="ascii")
    print(f"mark      {name} until {moment}")
'''

FIRST = """# One question, to see what comes back.
from client import ask

page = ask("/v1/shipments", {"limit": 100})
print("lines in the answer:", len(page["items"]))
one = page["items"][0]
print("the first one      :", one["shipment_id"], one["city"], one["status"], one["updated_at"])
print("next               :", page["next"])
"""

DRIFT = """# Reads all the shipments in two ways, while somebody at the courier changes one of them: python drift.py
from client import ask

EVERY = set(range(5001, 5731))


def by_page():
    rows, number = [], 1
    while True:
        page = ask("/v1/shipments", {"page": number, "moving": 1})
        rows += page["items"]
        if number == page["pages"]:
            return rows
        number += 1


def by_cursor():
    rows, cursor = [], None
    while True:
        page = ask("/v1/shipments", {"cursor": cursor, "moving": 1})
        rows += page["items"]
        cursor = page["next"]
        if cursor is None:
            return rows


for name, way in (("page number", by_page), ("cursor", by_cursor)):
    rows = way()
    never = sorted(EVERY - {row["shipment_id"] for row in rows})
    print(f"by {name:<12} {len(rows)} lines, never seen: {never or 'nobody'}")
"""

SAME = """# Do we have what the courier has? It counts the last line of each one in landing/, and asks for the totals: python same.py shipments
import json
import sys
from pathlib import Path

from client import ask

name = sys.argv[1] if len(sys.argv) > 1 else "shipments"
key, stamp = ("claim_id", "changed_at") if name == "claims" else ("shipment_id", "updated_at")
last, lines, files = {}, 0, sorted(Path("landing").glob(name + "_*.jsonl"))
for file in files:
    for line in file.read_text(encoding="ascii").splitlines():
        row = json.loads(line)
        lines += 1
        if row[key] not in last or row[stamp] >= last[row[key]][stamp]:
            last[row[key]] = row
print(f"landing   {len(files)} files, {lines} lines")
ours = {"count": len(last), "newest": max((row[stamp] for row in last.values()), default="nothing"), "money": sum(row.get("fee", 0) + row.get("amount", 0) for row in last.values())}
theirs = ask("/v1/summary", {"of": name})
print(f"ours      {ours['count']} {name}, until {ours['newest']}, {ours['money']} pounds")
print(f"theirs    {theirs['count']} {name}, until {theirs['newest']}, {theirs['money']} pounds")
print("SAME" if ours == theirs else "NOT THE SAME")
"""

BURST = """# Seven questions, one straight after the other: python burst.py
from client import once

for number in range(1, 8):
    answer = once("/v1/shipments", {"limit": 1})
    print(number, answer.status_code, "Retry-After:", answer.headers.get("Retry-After", "-"))
"""

PRACTICE = """# A button that no real company gives you. It changes the mood of the practice courier: python practice.py busy
#   calm, busy or down: how it answers.   nextday: 19 December has passed.   firstday: back to 18 December
import json
import sys

import requests

with open("config.json", encoding="utf-8") as file:
    address = json.load(file)["address"]
answer = requests.post(f"{address}/practice/{' '.join(sys.argv[1:])}", timeout=5)
if answer.status_code != 200:
    sys.exit("STOPPED  type one of: calm, busy, down, nextday, firstday")
print(f"The courier: {answer.json()['day']} December, {answer.json()['mode']}")
"""

DESIGN = """# Design: the shipments, from the courier to landing

- source: GET /v1/shipments, as API.md describes it
- target: landing/, one JSON object in each line, exactly as it came
- pattern: incremental, by updated_since
- watermark: the largest updated_at that we saved, in marks.json
- watermark_moves: after the file is complete
- same_time: updated_since brings the last line again. Twice is fine, missing is not
- questions: a timeout for each one, and we try again only when it can help
- secret: courier.env, and Git never sees it
"""

ERRORS = """what,then
400 one value in the question is wrong,
401 the token is wrong,
403 the token may not read this,
404 no such address,
429 too many questions,
500 something broke on their side,
503 busy,
no answer before the timeout,
"""

TASK = """# Shop courier: the task

The claims come from the same courier: damaged, late and lost. You bring them, all of them, and then only the new ones.
API.md says how /v1/claims answers. It is not the same shape as /v1/shipments, so read it first.

All your files are here already. Open them, write in them and save them. You make no new file.
Leave the courier running in its own window. In your window: source .venv/Scripts/activate, then source courier.env
If the last line of a long message says that the connection was refused, the courier is not running.

Part one: claims.py
- Use ask from client.py and save from landing.py. client.py is the one from the lecture.
- Bring all the claims, page by page, with limit 50.
- Save them with: save("claims", None, claims)
- Change nothing in a claim. Print no token.
- Look at it yourself: python claims.py, and after it python same.py claims
- Commit everything in Git. Then ask the checker: python ../check_courier.py --part 1

Part two: errors.csv and claims.py
- errors.csv: what,then. In then, write again if asking the same question again can help, and stop if it cannot.
- claims.py, incremental:
  It reads the watermark with read_mark("claims"), and sends it as changed_since.
  It saves with save("claims", since, claims), where since is that watermark.
  After the file is complete, it moves the watermark with write_mark("claims", ...) to the largest changed_at that came.
  A night can bring nothing at all. That is not an error, and the watermark stays.
- client.py has patient in it, as in the lecture: it waits and tries again, but not forever.
- Try it: python practice.py firstday, then claims.py, then python practice.py nextday, then claims.py again.
  After that: python practice.py busy, and claims.py again. At the end: python practice.py calm
- The checker plays six nights with your files, against a courier of its own. It takes less than a minute.
- Commit everything in Git. Then ask the checker: python ../check_courier.py --part 2
"""

if (HERE / "shop-courier").exists():
    print("STOPPED: shop-courier is already here. Nothing was changed.")
    sys.exit(1)

project = {"courier_api.py": API_CODE, "API.md": API_TEXT, "client.py": CLIENT, "landing.py": LANDING, "first.py": FIRST, "drift.py": DRIFT, "same.py": SAME, "burst.py": BURST, "practice.py": PRACTICE,
           "design.md": DESIGN, "errors.csv": ERRORS, "TASK.md": TASK,
           "extract.py": '# Brings the shipments, page by page, into landing/.\nfrom client import ask\nfrom landing import read_mark, save, write_mark\n',
           "claims.py": '# Brings the claims, page by page, into landing/. The shape of the answer is in API.md.\nfrom client import ask\nfrom landing import read_mark, save, write_mark\n',
           "config.json": '{\n    "address": "http://127.0.0.1:8032",\n    "timeout": 3\n}\n',
           "courier.env": "# The token of the courier. This file holds a secret, so Git leaves it out.\nexport COURIER_TOKEN='not-a-real-token'\n",
           "needs.txt": "requests>=2.32,<3\n",
           ".gitignore": ".venv/\n__pycache__/\ncourier.env\ncourier_now.json\nlanding/\nmarks.json\n"}

(HERE / "shop-courier").mkdir()
for name, text in project.items():
    (HERE / "shop-courier" / name).write_text(text, encoding="ascii", newline="\n")

print("Made  : shop-courier")
print("Data  : made up")
print("Token : a fake one, in courier.env")
