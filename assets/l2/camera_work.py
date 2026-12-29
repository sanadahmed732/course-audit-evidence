# FOR THE RECORDING ONLY. Do not give this file to learners.
# Takes the quotes away from line 6 of scripts/count_paid.sh, for cue 2-P16.
# Copy it into /c/course/02/scripts, then: python scripts/camera_work.py
# Screen output is ASCII only.
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "count_paid.sh"
RIGHT = 'grep Paid "$1" | wc -l'

text = SCRIPT.read_text(encoding="ascii") if SCRIPT.exists() else ""
if RIGHT not in text:
    print("STOPPED: scripts/count_paid.sh is not the one of cue 2-P15. Record that cue first.")
    sys.exit(1)
SCRIPT.write_text(text.replace(RIGHT, "grep Paid $1 | wc -l"), encoding="ascii", newline="\n")
print("Ready to record")