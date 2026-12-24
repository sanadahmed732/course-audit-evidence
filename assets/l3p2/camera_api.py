"""Puts get_order.sh into the state cue 3-P18 needs: curl without -f on line 2."""
import os

PATH = os.path.join("scripts", "get_order.sh")

if not os.path.exists(PATH):
    raise SystemExit("scripts/get_order.sh is not there yet: record cue 3-P07 first")
lines = open(PATH, encoding="utf-8", newline="").read().split("\n")
for i, line in enumerate(lines):
    if "curl -s -f" in line:
        lines[i] = line.replace("curl -s -f", "curl -s", 1)
        break
else:
    raise SystemExit("line 2 of get_order.sh does not have curl -s -f in it")
open(PATH, "w", encoding="utf-8", newline="").write("\n".join(lines))
print("Ready to record")
