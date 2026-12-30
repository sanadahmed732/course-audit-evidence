"""Warm a part-two take by replaying part one - answers and commands - and prove it.

A part two starts on a machine that has part one's CODE and not its DATA, because the data is
made on camera: the camera types the model answer into the file at the page that completes a
function, then runs that page's commands. Replaying only the commands warms a tree full of
stubs, and a stub is worse than nothing because it looks like success. So this replays the
lecture the way the camera plays it, using the kit's own camera helper, and then checks the
filesystem for the answers and for the artefacts.

    python warm-replay.py --root C:/de-course --lecture 40 --artefact data/orders.csv

Prints one WARM-REPLAY line and one WARM-ARTEFACT line per artefact. Exit codes:
    0  replayed, every answer present, every artefact present
    1  the replay failed, or an answer or artefact is missing (the reason is on the line)
    3  no camera helper for this lecture - the caller falls back to its own command replay

Nothing here is specific to a lecture: the pages, the answers and the page order all come from
the kit's own pages.json and part-two-pages.json.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return None


def first_part_two_page(path):
    data = load(path)
    if not data:
        return None
    for page in data.get("pages", []):
        if page.get("type") == "capture":
            return page.get("id")
    return None


def typed_entries(path):
    """Every model answer part one types, in page order: (file, text)."""
    data = load(path)
    if not data:
        return []
    found = []
    for page in data.get("pages", []):
        for item in page.get("typed") or []:
            text = (item.get("text") or "").strip()
            name = item.get("file") or ""
            if text and name:
                found.append((name, text))
    return found


COMMAND = re.compile(r"[Tt]ype: (.+) , press Enter\.")
AGAIN = "Type !! and press Enter."


def command_count(path):
    """How many command lines part one runs - the same rules the camera helper uses."""
    data = load(path)
    if not data:
        return 0
    total = 0
    for page in data.get("pages", []):
        for text in page.get("do") or []:
            if COMMAND.search(str(text)) or str(text) == AGAIN:
                total += 1
    return total


def data_paths(lines):
    """Paths a command line reads or writes under data/ or lake/."""
    found = []
    for line in lines:
        for token in re.findall(r"[A-Za-z0-9_./-]*(?:data|lake)/[A-Za-z0-9_./-]+", line):
            token = token.strip("'\"")
            if token and token not in found:
                found.append(token)
    return found


def declared_artefacts(beatset):
    """The part-two beatset may name its artefacts; that is the clearest declaration there is."""
    if not beatset:
        return []
    warm = beatset.get("warm")
    if isinstance(warm, dict):
        names = warm.get("artefacts") or warm.get("artifacts") or []
        return [str(n) for n in names]
    return []


def guessed_artefacts(beatset):
    """No declaration: the first beat of part two that names a data file must find it present."""
    if not beatset:
        return []
    for beat in beatset.get("beats", []):
        paths = data_paths([str(x) for x in (beat.get("lines") or [])])
        if paths:
            return paths
    return []


def main():
    ap = argparse.ArgumentParser(description="Replay part one before a part-two take")
    ap.add_argument("--root", required=True, help="folder that holds lecture-<n>")
    ap.add_argument("--lecture", type=int, required=True)
    ap.add_argument("--beatset", default="", help="the part-two beatset, for declared artefacts")
    ap.add_argument("--artefact", action="append", default=[],
                    help="an artefact the replay must leave behind, relative to the film folder")
    options = ap.parse_args()

    root = Path(options.root)
    folder = root / ("lecture-%d" % options.lecture)
    helper = root / ("camera_lecture_%d.py" % options.lecture)
    if not helper.exists():
        helper = root / "assets" / ("l%d" % options.lecture) / ("camera_lecture_%d.py" % options.lecture)
    if not helper.exists():
        print("WARM-REPLAY-NO-CAMERA lecture=%d looked=%s" % (options.lecture, helper))
        return 3

    pages_one = root / "pages.json"
    pages_two = root / "part-two-pages.json"
    target = first_part_two_page(pages_two)
    if not target:
        print("WARM-REPLAY-NO-PAGES no capture page in %s" % pages_two)
        return 1

    answers = typed_entries(pages_one)
    commands = command_count(pages_one)
    beatset = load(options.beatset) if options.beatset else None
    artefacts = list(options.artefact) or declared_artefacts(beatset) or guessed_artefacts(beatset)

    started = time.time()
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run([sys.executable, str(helper), "--root", str(root), target],
                          cwd=str(root), env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT)
    output = done.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
    seconds = round(time.time() - started, 1)
    tail = " | ".join(line for line in output.splitlines() if line.strip())[-400:]

    present, missing = 0, []
    for name, text in answers:
        path = folder / name
        try:
            body = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            body = ""
        if text in body:
            present += 1
        else:
            missing.append("%s: %s" % (name, text[:48]))

    absent = []
    for name in artefacts:
        path = Path(name)
        if not path.is_absolute():
            path = folder / name
        if path.exists():
            print("WARM-ARTEFACT ok %s" % name)
        else:
            absent.append(name)
            print("WARM-ARTEFACT missing %s" % name)

    print("WARM-REPLAY rc=%d page=%s answers=%d/%d commands=%d artefacts=%d/%d seconds=%s out=%s"
          % (done.returncode, target, present, len(answers), commands, len(artefacts) - len(absent),
             len(artefacts), seconds, tail))
    if done.returncode != 0:
        print("WARM-FAIL replay rc=%d page=%s out=%s" % (done.returncode, target, tail))
        return 1
    if absent:
        print("WARM-FAIL-ARTEFACT missing=%s" % ",".join(absent))
        return 1
    if answers and present == 0:
        print("WARM-FAIL-NO-ANSWERS the replay ran and not one model answer is in its file: %s"
              % "; ".join(missing[:3]))
        return 1
    if missing:
        print("WARM-FAIL-STUB %d of %d answers missing: %s"
              % (len(missing), len(answers), "; ".join(missing[:3])))
        return 1
    print("WARM-OK commands=%d answers=%d artefacts=%d seconds=%s"
          % (commands, present, len(artefacts), seconds))
    return 0


if __name__ == "__main__":
    sys.exit(main())
