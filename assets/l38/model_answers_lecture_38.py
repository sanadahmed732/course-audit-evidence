"""Lecture 38 part one model answers. HELD BACK FROM LEARNERS.

    python model_answers_lecture_38.py --show
    python model_answers_lecture_38.py --apply --folder lecture-38            (all six steps)
    python model_answers_lecture_38.py --apply --folder lecture-38 --upto 3   (steps 1 to 3)

--apply types each answer under its comment, exactly as on camera.
A step that already has code under it is left alone.
"""
import argparse
from pathlib import Path

# step: (file, the comment the lines are typed under, the typed lines)
STEPS = {
    1: ('diagnose.py', '# keep only the events of this run', [
        'selected = [event for event in events if event["run_id"] == run_id]',
    ]),
    2: ('diagnose.py', '# find the error that happened before all the others', [
        'errors = [event for event in events if event["level"] == "ERROR"]',
        'first = min(errors, key=lambda event: event["time"], default=None)',
    ]),
    3: ('diagnose.py', '# which steps started but never finished?', [
        'started = [e["step"] for e in events if e["event"] == "started"]',
        'finished = {e["step"] for e in events if e["event"] == "finished"}',
        'unfinished = [step for step in started if step not in finished]',
    ]),
    4: ('diagnose.py', '# the original exception is printed first', [
        'found = [line for line in trace.splitlines() if EXCEPTION.match(line)]',
        'root = found[0] if found else None',
    ]),
    5: ('diagnose.py', '# can the same run pass if we only wait?', [
        'name = root.split(":")[0].split(".")[-1]',
        'kind = "TRANSIENT" if name in TRANSIENT else "PERMANENT"',
    ]),
    6: ('diagnose.py', '# hide the quoted values, then the numbers', [
        'masked = re.sub(r"\'[^\']*\'", "\'?\'", root)',
        'fingerprint = re.sub(r"\\d+", "#", masked)',
    ]),
}


def type_answer(folder, answer):
    """Insert the lines of one answer. Returns False when already there."""
    name, marker, typed = answer
    path = Path(folder) / name
    lines = path.read_text(encoding="utf-8").splitlines()
    at = [line.strip() for line in lines].index(marker)
    if lines[at + 1].strip() == typed[0]:
        return False
    indent = lines[at][:len(lines[at]) - len(lines[at].lstrip())]
    lines[at + 1:at + 1] = [indent + text for text in typed]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return True


def apply(folder, upto=6):
    return [step for step in range(1, upto + 1)
            if type_answer(folder, STEPS[step])]


def main():
    parser = argparse.ArgumentParser(description="Lecture 38 part one answers")
    parser.add_argument("--show", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--folder", default=".")
    parser.add_argument("--upto", type=int, choices=range(1, 7), default=6)
    options = parser.parse_args()
    if options.apply:
        print(f"Applied steps: {apply(options.folder, options.upto)}")
        return
    for step, (name, marker, typed) in STEPS.items():
        print(f"step {step}, {name}", marker, *typed, sep="\n")


if __name__ == "__main__":
    main()
