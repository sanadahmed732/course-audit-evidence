# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-contract, with one mistake that is there on purpose, and commits them.
#   python ../camera_contract.py 1   for cue 17
#   python ../camera_contract.py 2   for cue 28-P15
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-contract"

files = {
    "1": {
        "kinds.csv": r"""change,kind
a new column arrives,compatible
the branch is not sent any more,breaking
amount is now called total,breaking
amount is 120 EGP and no longer 120,breaking
the columns come in another order,compatible
amount is in piasters and no longer in pounds,breaking
the coupon was optional and now it always comes,compatible
the branch always came and now it can be empty,breaking
""",
        "compare.py": r"""import json
import sys


def read(path):
    with open(path, encoding="utf-8") as file:
        return {field["name"]: field for field in json.load(file)["fields"]}


old, new = read(sys.argv[1]), read(sys.argv[2])
found = []
for name in sorted(old | new):
    if name not in old:
        found.append(("OK", name, "added"))
    elif name not in new:
        found.append(("BREAKING" if old[name]["required"] else "OK", name, "removed"))
    else:
        if old[name]["type"] != new[name]["type"]:
            found.append(("BREAKING", name, "type"))
        if old[name]["required"] and not new[name]["required"]:
            found.append(("OK", name, "optional"))
        if new[name]["required"] and not old[name]["required"]:
            found.append(("OK", name, "required"))
for line in found:
    print(*line)
sys.exit(1 if any(line[0] == "BREAKING" for line in found) else 0)
""",
    },
    "2": {
        "deliveries.json": r"""{
    "source": "deliveries of the shop",
    "owner": "delivery team",
    "version": 1,
    "arrives": "every night",
    "fields": [
        {"name": "delivery_id", "type": "integer", "required": true, "personal": false, "store": true, "keep_days": null},
        {"name": "order_id", "type": "integer", "required": true, "personal": false, "store": true, "keep_days": null},
        {"name": "branch", "type": "text", "required": true, "personal": false, "store": true, "keep_days": null},
        {"name": "driver_id", "type": "integer", "required": false, "personal": true, "store": true, "keep_days": 90, "why": "a report counts the deliveries of each driver"},
        {"name": "driver", "type": "text", "required": false, "personal": true, "store": false, "keep_days": null, "why": "driver_id is enough for the report"},
        {"name": "driver_phone", "type": "text", "required": false, "personal": true, "store": false, "keep_days": null, "why": "no report asks for it"},
        {"name": "address", "type": "text", "required": true, "personal": true, "store": false, "keep_days": null, "why": "it says where a customer lives, and no report asks for it"},
        {"name": "left_on", "type": "date", "required": true, "personal": false, "store": true, "keep_days": null},
        {"name": "minutes", "type": "integer", "required": false, "personal": false, "store": true, "keep_days": null},
        {"name": "fee", "type": "number", "required": true, "unit": "EGP", "personal": false, "store": true, "keep_days": null},
        {"name": "door_note", "type": "text", "required": false, "personal": false, "store": true, "keep_days": null},
        {"name": "rating", "type": "integer", "required": false, "personal": false, "store": true, "keep_days": null}
    ]
}
""",
        "expire_drivers.sql": r"""UPDATE landing.deliveries
SET driver_id = NULL
WHERE driver_id IS NOT NULL AND left_on < date :'today' - 90;
""",
    },
}
messages = {"1": "Compare two versions", "2": "Write the contract of the deliveries"}


def git(*words):
    done = subprocess.run(["git", *words], cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
        sys.exit(1)


if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-contract here.")
    sys.exit(1)
git("add", ".")
git("commit", "--allow-empty", "-m", "Keep the work of the lecture")
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
git("add", ".")
git("commit", "--allow-empty", "-m", messages[sys.argv[1]])
print("Ready to record")
