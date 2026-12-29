"""Lecture 37 camera helper. RECORDING SIDE ONLY, run off camera.

Run it in /c/de-course, with the page files, the start script, both checkers
and both answer files next to it:

    python camera_lecture_37.py --list
    python camera_lecture_37.py p10
    python camera_lecture_37.py q09
    python camera_lecture_37.py --rehearse --part 1

Part one pages are p01, p02 and so on; part two pages are q01, q02 and
so on. A page id puts lecture-37 in the exact state the page starts from.
--rehearse plays every capture page in a temporary folder: it types the lines,
runs the commands in Git Bash and looks for every output the page promises.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
import model_answers_lecture_37 as answers_one
import model_answers_lecture_37_part_two as answers_two
import start_lecture_37 as start

HERE = Path(__file__).resolve().parent
FILES = {1: "pages.json", 2: "part-two-pages.json"}
ANSWERS = {1: answers_one, 2: answers_two}
CHECKERS = {1: "check_lecture_37.py", 2: "check_lecture_37_part_two.py"}
RUN = "python run_reconcile.py"
FIX = "python repair_load.py"
# Commands that must have run before a page starts.
SETUP = {"p25": ["python run_quality.py data/orders_2026-03-01.csv"],
         "q26": [FIX], "q28": [RUN, FIX, RUN]}
COMMAND = re.compile(r"[Tt]ype: (.+) , press Enter\.")
ABSENT = "no output line says "


def captures(part):
    """Return (steps finished before the page, page) for capture pages."""
    text = (HERE / FILES[part]).read_text(encoding="utf-8")
    found, steps = [], 0
    for page in json.loads(text)["pages"]:
        if page["type"] == "capture":
            found.append((steps, page))
            steps += bool(page["typed"])
    return found


def run(command, folder):
    """Run one command line in bash and return everything it printed."""
    bash = shutil.which("bash")
    if bash is None:
        sys.exit("bash was not found. Run this from Git Bash.")
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run([bash, "-c", command], cwd=folder, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return done.stdout.decode("utf-8").replace("\r\n", "\n")


def set_state(folder, part, steps, page):
    start.prepare_part(folder, part, reset=True, quiet=True)
    if steps:
        ANSWERS[part].apply(folder, steps)
    for command in SETUP.get(page["id"], []):
        run(command, folder)


def type_lines(folder, page):
    """Type each line after its anchor, indenting the way VS Code does."""
    for item in page["typed"]:
        path = folder / item["file"]
        lines = path.read_text(encoding="utf-8").splitlines()
        at = [line.strip() for line in lines].index(item["after"])
        indent = len(lines[at]) - len(lines[at].lstrip())
        if lines[at].endswith(":"):
            indent += 4
        lines.insert(at + 1, " " * indent + item["text"])
        path.write_text("\n".join(lines) + "\n", encoding="utf-8",
                        newline="\n")


def rehearse(part):
    failed = 0
    pages = captures(part)
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary) / start.FOLDER
        shutil.copy(HERE / CHECKERS[part], temporary)
        for steps, page in pages:
            set_state(folder, part, steps, page)
            if page["typed"]:
                type_lines(folder, page)
                output = run(f"python ../{CHECKERS[part]}", folder)
                expected = [f"{steps + 1} of 6 passed"]
            else:
                commands = [match[1] for text in page["do"]
                            if (match := COMMAND.search(text))]
                output = "".join(run(text, folder) for text in commands)
                expected = page["see"]
            problems = []
            for text in expected:
                if text.startswith(ABSENT):
                    if text.removeprefix(ABSENT) in output:
                        problems.append(f"must not appear: {text}")
                elif text not in output:
                    problems.append(f"not seen: {text}")
            if not output.isascii():
                problems.append("output is not ASCII")
            failed += bool(problems)
            print(f"{'FAIL' if problems else 'PASS'} - {page['id']} "
                  f"{page['title']}")
            for problem in problems:
                print(f"       {problem}")
    print(f"{len(pages) - failed} of {len(pages)} capture pages passed")
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description="Lecture 37 camera helper")
    parser.add_argument("page", nargs="?")
    parser.add_argument("--part", type=int, choices=[1, 2], default=1,
                        help="which part to rehearse")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--rehearse", action="store_true")
    parser.add_argument("--root", default=".",
                        help="folder that holds lecture-37")
    options = parser.parse_args()
    if options.rehearse:
        return rehearse(options.part)
    for part in FILES:
        for steps, page in captures(part):
            if options.list:
                print(f"{page['id']}  {page['title']}")
            elif page["id"] == options.page:
                set_state(Path(options.root) / start.FOLDER, part, steps, page)
                print(f"Ready for {page['id']}: {page['title']}")
                return 0
    if options.list:
        return 0
    print("No such capture page. Use --list.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
