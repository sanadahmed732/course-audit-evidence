"""Lecture 38 camera helper. RECORDING SIDE ONLY, run off camera.

Run it in /c/de-course, with the page files, the start script and both
checkers next to it:

    python camera_lecture_38.py --list
    python camera_lecture_38.py p10
    python camera_lecture_38.py q08
    python camera_lecture_38.py --sequence --part 2
    python camera_lecture_38.py --rehearse --part 2

A page id puts lecture-38 in the exact state the page starts from: a fresh
start, then every capture page before it, both its typing and its commands.
--sequence plays all the capture pages of a part in order, in one folder that
is started once and never reset, like the lecture itself.
--rehearse prepares every capture page on its own, exactly like a page id
does, and then plays it.
Both type the lines, run the commands in Git Bash and look for every output
that the page promises.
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
import start_lecture_38 as start

HERE = Path(__file__).resolve().parent
FILES = {1: "pages.json", 2: "part-two-pages.json"}
CHECKERS = {1: "check_lecture_38.py", 2: "check_lecture_38_part_two.py"}
CHECKED = {1: "diagnose.py", 2: "investigate.py"}
COMMAND = re.compile(r"[Tt]ype: (.+) , press Enter\.")
AGAIN = "Type !! and press Enter."


def captures(part):
    text = (HERE / FILES[part]).read_text(encoding="utf-8")
    return [page for page in json.loads(text)["pages"]
            if page["type"] == "capture"]


def commands(page, last=None):
    """Return the command lines of a page. !! repeats the last command."""
    found = []
    for text in page["do"]:
        if match := COMMAND.search(text):
            found.append(match[1])
        elif text == AGAIN:
            found.append(found[-1] if found else last)
    return found


def run(command, folder):
    """Run command lines in one bash and return everything it printed."""
    bash = shutil.which("bash")
    if bash is None:
        sys.exit("bash was not found. Run this from Git Bash.")
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    done = subprocess.run([bash, "-c", command], cwd=folder, env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return done.stdout.decode("utf-8").replace("\r\n", "\n")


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


def set_state(folder, part, page):
    """Fresh start, then replay every capture page before this one."""
    start.prepare_part(folder, part, reset=True, quiet=True)
    last = None
    for earlier in captures(part):
        if earlier["id"] == page["id"]:
            break
        type_lines(folder, earlier)
        if lines := commands(earlier, last):
            run("\n".join(lines), folder)
            last = lines[-1]
    return last


def rehearse(part, sequence):
    failed = steps = 0
    last = None
    pages = captures(part)
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary) / start.FOLDER
        shutil.copy(HERE / CHECKERS[part], temporary)
        if sequence:
            start.prepare_part(folder, part, reset=True, quiet=True)
        for page in pages:
            if not sequence:
                last = set_state(folder, part, page)
            if page["typed"]:
                type_lines(folder, page)
                steps += page["typed"][0]["file"] == CHECKED[part]
                output = run(f"python ../{CHECKERS[part]}", folder)
                expected = [f"{steps} of 6 passed"]
            else:
                lines = commands(page, last)
                output = run("\n".join(lines), folder)
                last = lines[-1]
                expected = page["see"]
            problems = [f"not seen: {text}" for text in expected
                        if text not in output]
            if not output.isascii():
                problems.append("output is not ASCII")
            failed += bool(problems)
            print(f"{'FAIL' if problems else 'PASS'} - {page['id']} "
                  f"{page['title']}")
            for problem in problems:
                print(f"       {problem}")
    way = "in one folder, in order" if sequence else "each from its own state"
    print(f"{len(pages) - failed} of {len(pages)} capture pages passed, {way}")
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description="Lecture 38 camera helper")
    parser.add_argument("page", nargs="?")
    parser.add_argument("--part", type=int, choices=[1, 2], default=1,
                        help="which part to play")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--rehearse", action="store_true")
    parser.add_argument("--sequence", action="store_true")
    parser.add_argument("--root", default=".",
                        help="folder that holds lecture-38")
    options = parser.parse_args()
    if options.rehearse or options.sequence:
        return rehearse(options.part, options.sequence)
    for part in FILES:
        for page in captures(part):
            if options.list:
                print(f"{page['id']}  {page['title']}")
            elif page["id"] == options.page:
                set_state(Path(options.root) / start.FOLDER, part, page)
                print(f"Ready for {page['id']}: {page['title']}")
                return 0
    if options.list:
        return 0
    print("No such capture page. Use --list.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
