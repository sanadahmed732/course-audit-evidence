# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-courier, with one mistake that is there on purpose, and commits them.
#   python ../camera_courier.py 1   for cue 15
#   python ../camera_courier.py 2   for cue 32-P14
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-courier"

files = {
    "1": {
        "claims.py": r"""# Brings the claims, page by page, into landing/. The shape of the answer is in API.md.
from client import ask
from landing import read_mark, save, write_mark

claims, last = [], 0
while True:
    page = ask("/v1/claims", {"limit": 50, "after_id": last})
    claims += page["data"]
    if len(page["data"]) < 50:
        break
    last = page["data"][-1]["claim_id"]
save("claims", None, claims)
""",
    },
    "2": {
        "claims.py": r"""# Brings the claims, page by page, into landing/. The shape of the answer is in API.md.
from client import ask
from landing import read_mark, save, write_mark

since = read_mark("claims")
claims, last = [], 0
while True:
    page = ask("/v1/claims", {"limit": 50, "after_id": last, "changed_since": since})
    claims += page["data"]
    write_mark("claims", max(claim["changed_at"] for claim in claims))
    if not page["more"]:
        break
    last = page["data"][-1]["claim_id"]
if claims:
    save("claims", since, claims)
""",
        "errors.csv": r"""what,then
400 one value in the question is wrong,stop
401 the token is wrong,stop
403 the token may not read this,stop
404 no such address,stop
429 too many questions,again
500 something broke on their side,again
503 busy,again
no answer before the timeout,again
""",
    },
}
messages = {"1": "Bring the claims, page by page", "2": "Say what we ask again, and bring only the new claims"}


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)


if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-courier here.")
    sys.exit(1)
git("add", ".")
git("commit", "--allow-empty", "-m", "Keep the work of the lecture")
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
