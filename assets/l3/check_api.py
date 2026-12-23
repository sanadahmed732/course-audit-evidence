# Checks the work of this lecture. Screen output is ASCII only.
import json
import platform
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

PROJECT = Path(__file__).resolve().parent.parent
SAVED = PROJECT / "logs" / "order_1007.txt"
URL = "http://localhost:8000/orders/1007"
missing = []


def check(name, ok, detail=""):
    print(f"{'OK     ' if ok else 'MISSING'}  {name:<16}{detail}".rstrip())
    if not ok:
        missing.append(name)


try:
    with urlopen(URL, timeout=3) as response:
        status = response.status
        order = json.load(response)
except (URLError, TimeoutError):
    status, order = None, None

text = SAVED.read_text(encoding="ascii") if SAVED.exists() else ""
head, _, body = text.partition("\n\n")
try:
    saved_order = json.loads(body)
except ValueError:

    saved_order = None

check("Python 3.14", sys.version_info[:2] == (3, 14), platform.python_version())
check("API answers", status == 200, str(status))
check("Saved status", head.startswith("HTTP/1.1 200"))
check("Saved headers", "Content-Type: application/json" in head)
check("Saved order", order is not None and saved_order == order)

if missing:
    print("NOT READY: " + ", ".join(missing))
    sys.exit(1)
print("READY")
