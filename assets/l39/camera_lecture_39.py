"""Lecture 39 camera helper and continuous-run gate. RECORDING SIDE ONLY.

Run it in /c/de-course, with the page files, the start script and both
checkers next to it:

    python camera_lecture_39.py --list
    python camera_lecture_39.py --continuous
    python camera_lecture_39.py q12

--continuous is the gate of this project. It writes the clean source tree
once, in a temporary folder, and then plays every capture page of both parts
in order, p pages and then q pages, in that one folder. Nothing is reset, not
even between the parts. It prints every command with its raw output, and looks
for every line that the page promises, in the promised order.

A page id is for a retake only: it deletes the project folder, starts again
from the clean source tree and replays every page before the one you name.
"""
import argparse
import json
import os
import platform
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
import start_lecture_39 as start

HERE = Path(__file__).resolve().parent
PARTS = [("ONE", "pages.json", "check_lecture_39.py"),
         ("TWO", "part-two-pages.json", "check_lecture_39_part_two.py")]
COMMAND = re.compile(r"[Tt]ype: (.+) , press Enter\.")
AGAIN = "Type !! and press Enter."


def captures():
    """Return every capture page of both parts, in lecture order."""
    found = []
    for part, name, checker in PARTS:
        text = (HERE / name).read_text(encoding="utf-8")
        found += [(part, checker, page) for page in json.loads(text)["pages"]
                  if page["type"] == "capture"]
    return found


def commands(page, last):
    """Return the command lines of a page. !! repeats the last command."""
    lines = []
    for text in page["do"]:
        if match := COMMAND.search(text):
            last = match[1]
            lines.append(last)
        elif text == AGAIN:
            lines.append(last)
    return lines, last


def run(lines, folder):
    """Run the lines of one page in one bash and return what they printed."""
    bash = shutil.which("bash")
    if bash is None:
        sys.exit("bash was not found. Run this from Git Bash.")
    script = "\n".join(f"echo '$ '{shell_quote(line)}\n{line}"
                       for line in lines)
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run([bash, "-c", script], cwd=folder, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return done.stdout.decode("utf-8").replace("\r\n", "\n")


def shell_quote(text):
    return "'" + text.replace("'", "'\\''") + "'"


def type_lines(folder, page):
    """Type each line after its anchor, at the same indentation."""
    for item in page["typed"]:
        path = folder / item["file"]
        lines = path.read_text(encoding="utf-8").splitlines()
        at = [line.strip() for line in lines].index(item["after"])
        indent = lines[at][:len(lines[at]) - len(lines[at].lstrip())]
        lines.insert(at + 1, indent + item["text"])
        path.write_text("\n".join(lines) + "\n", encoding="utf-8",
                        newline="\n")


def missing_lines(expected, output):
    """Return the promised lines that did not appear in this order."""
    lines = [line for line in output.splitlines() if not line.startswith("$ ")]
    missing, at = [], 0
    for text in expected:
        for number in range(at, len(lines)):
            if text in lines[number]:
                at = number + 1
                break
        else:
            missing.append(text)
    return missing


def continuous():
    pages, failed, last = captures(), 0, None
    counts = {"ONE": [0, 0], "TWO": [0, 0]}
    clock = datetime.now(timezone.utc).isoformat(timespec="seconds")
    system = f"{platform.system()} {platform.release()}"
    with tempfile.TemporaryDirectory() as temporary:
        folder = start.write_tree(Path(temporary) / start.FOLDER)
        for _, _, checker in PARTS:
            shutil.copy(HERE / checker, temporary)
        steps, current = 0, None
        for part, checker, page in pages:
            if part != current:
                current, steps = part, 0
                print(f"=== CONTINUOUS RUN, PART {part}: gate started {clock}, "
                      f"{system}, Python {platform.python_version()} ===")
                if part == "ONE":
                    names = sorted(path.relative_to(folder).as_posix()
                                   for path in folder.rglob("*")
                                   if path.is_file())
                    print("clean source tree, written once: "
                          + ", ".join(names))
                else:
                    print("same folder, same warehouse, no reset")
            print(f"\n--- {page['id']} {page['title']}")
            if page["typed"]:
                type_lines(folder, page)
                steps += 1
                for item in page["typed"]:
                    print(f"typed in {item['file']}: {item['text']}")
                output = run([f"python ../{checker} | tail -n 1"], folder)
                problems = missing_lines([f"{steps} of 6 passed"], output)
            else:
                lines, last = commands(page, last)
                output = run(lines, folder)
                problems = missing_lines(page["see"], output)
            print(output, end="")
            if not output.isascii():
                problems.append("(the output is not ASCII)")
            counts[part][0] += not problems
            counts[part][1] += 1
            failed += bool(problems)
            print(f"{'FAIL' if problems else 'PASS'} - {page['id']}")
            for text in problems:
                print(f"       not seen in order: {text}")
            sys.stdout.flush()
            if [item for item in pages if item[0] == part][-1][2] is page:
                print(f"\nPart {part}: {counts[part][0]} of {counts[part][1]} "
                      "capture pages passed")
        with closing(sqlite3.connect(folder / "warehouse.db")) as db:
            runs = db.execute("SELECT run_id, day, status, message FROM runs "
                              "ORDER BY run_id").fetchall()
        print("\nRuns recorded by the project, from first to last:")
        for run_id, day, status, message in runs:
            print(f"  {run_id:2} {day} {status:11} {message}".rstrip())
        unbroken = [item[0] for item in runs] == list(range(1, len(runs) + 1))
        print(f"Run numbers without a gap: {'yes' if unbroken else 'NO'}")
        print(f"Continuous run: {len(pages) - failed} of {len(pages)} capture "
              "pages passed, one clean start, no reset")
    return 0 if unbroken and not failed else 1


def prepare(root, name):
    """Rebuild the project up to the start of one page."""
    folder, last = Path(root) / start.FOLDER, None
    shutil.rmtree(folder, ignore_errors=True)
    start.write_tree(folder)
    for _, _, page in captures():
        if page["id"] == name:
            print(f"Ready for {name}: {page['title']}")
            if AGAIN in page["do"]:
                print(f"The last command must be: {last}")
            return 0
        type_lines(folder, page)
        lines, last = commands(page, last)
        if lines:
            run(lines, folder)
    return 2


def main():
    parser = argparse.ArgumentParser(description="Lecture 39 camera helper")
    parser.add_argument("page", nargs="?")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--continuous", action="store_true")
    parser.add_argument("--root", default=".",
                        help="folder that holds lecture-39")
    options = parser.parse_args()
    if options.continuous:
        return continuous()
    names = [page["id"] for _, _, page in captures()]
    if options.list:
        for _, _, page in captures():
            print(f"{page['id']}  {page['title']}")
        return 0
    if options.page not in names:
        print("No such capture page. Use --list.")
        return 2
    return prepare(options.root, options.page)


if __name__ == "__main__":
    sys.exit(main())
