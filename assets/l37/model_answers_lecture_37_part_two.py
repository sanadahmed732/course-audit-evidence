"""Lecture 37 part two model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_37_part_two.py --show
    python model_answers_lecture_37_part_two.py --apply --folder lecture-37            (all six steps)
    python model_answers_lecture_37_part_two.py --apply --folder lecture-37 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

TARGET = "reconcile.py"
# step: the comment the lines are typed under
MARKERS = {
    1: '# rows that are neither loaded nor quarantined',
    2: '# add up both sides, then subtract',
    3: '# compare the keys in both directions',
    4: '# compare the values of the shared keys',
    5: '# keep the keys that changed after the extract',
    6: '# is the newest load too old, or missing?',
}
# (indent inside the function body, text typed)
STEPS = {
    1: [
        (0, 'gap = source_count - quarantined_count - loaded_count'),
    ],
    2: [
        (0, 'expected_total = sum(row["amount_cents"] for row in expected.values())'),
        (0, 'loaded_total = sum(row["amount_cents"] for row in loaded.values())'),
        (0, 'gap = expected_total - loaded_total'),
    ],
    3: [
        (0, 'missing = sorted(expected.keys() - loaded.keys())'),
        (0, 'extra = sorted(loaded.keys() - expected.keys())'),
    ],
    4: [
        (0, 'shared = expected.keys() & loaded.keys()'),
        (0, 'mismatched = sorted(key for key in shared if expected[key] != loaded[key])'),
    ],
    5: [
        (0, 'late = {key for key, moment in changed_at.items() if moment > cutoff}'),
    ],
    6: [
        (0, 'if newest is None or now - newest > MAX_AGE:'),
        (4, 'status = "STALE"'),
    ],
}


def apply(folder, upto=6):
    path = Path(folder) / TARGET
    lines = path.read_text(encoding="utf-8").splitlines()
    applied = []
    for step in range(1, upto + 1):
        at = lines.index("    " + MARKERS[step]) + 1
        if not lines[at].startswith("    return"):
            continue
        lines[at:at] = [" " * (4 + indent) + text for indent, text in STEPS[step]]
        applied.append(step)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return applied


def main():
    parser = argparse.ArgumentParser(description="Lecture 37 part two answers")
    parser.add_argument("--show", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--folder", default=".")
    parser.add_argument("--upto", type=int, choices=range(1, 7), default=6)
    options = parser.parse_args()
    if options.apply:
        print(f"Applied steps: {apply(options.folder, options.upto)}")
        return
    for step, lines in STEPS.items():
        print(MARKERS[step])
        for indent, text in lines:
            print(" " * indent + text)


if __name__ == "__main__":
    main()
