"""Checks part two. Needs check_lecture_36.py in the same folder.
Works on a copy, so your files are not changed."""
import csv
import json
import shutil
import sys
import tempfile
from pathlib import Path

from check_lecture_36 import HERE, HOME, check, load, results, run


def detect(folder, name, code, *lines):
    got, out = run(folder, "detect_schema.py", "incoming/" + name)
    return got == code and all(line in out for line in lines)


def accept(folder):
    code, out = run(folder, "detect_schema.py", "incoming/day_added.csv", "--accept")
    schema = json.loads((folder / "data/expected_schema.json").read_text(encoding="utf-8"))
    return (code == 0 and out[-1] == "decision : CONTINUE, saved as version 2"
            and schema["version"] == 2
            and schema["columns"]["email"] == {"type": "text", "nullable": True}
            and detect(folder, "day_added.csv", 0, "added : none"))


def nulls(path, schema):
    find = load(path).find_null_violations
    with open(HOME / "incoming/day_nulls.csv", encoding="utf-8", newline="") as f:
        bad = list(csv.DictReader(f))
    with open(HOME / "incoming/day_ok.csv", encoding="utf-8", newline="") as f:
        good = list(csv.DictReader(f))
    spaces = [{**good[0], "updated_at": "  ", "customer_id": "", "phone": ""}]
    no_id = [{k: v for k, v in good[0].items() if k != "customer_id"}]
    return (find(bad, schema) == ["customer_id"] and find(good, schema) == []
            and find(spaces, schema) == ["customer_id", "updated_at"]
            and find(no_id, schema) == [] and find([], schema) == [])


def main():
    answers = Path(sys.argv[1]) if len(sys.argv) > 1 else HOME / "task_two.py"
    if not HOME.exists():
        print("lecture-36 is missing. Run: python start_lecture_36.py")
        return 1
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp) / "work"
        shutil.copytree(HOME, folder)
        from start_lecture_36 import build
        build(Path(temp) / "fresh")
        clean = Path(temp) / "fresh/data/expected_schema.json"
        shutil.copy(clean, folder / "data/expected_schema.json")
        schema = json.loads(clean.read_text(encoding="utf-8"))["columns"]
        check("same schema: continue", lambda: detect(
            folder, "day_ok.csv", 0, "added : none", "decision : CONTINUE"))
        check("added column: continue and review", lambda: detect(
            folder, "day_added.csv", 0, "added : email",
            "decision : CONTINUE, review the new columns"))
        check("renamed column: stop", lambda: detect(
            folder, "day_renamed.csv", 1, "added : mobile", "removed : phone",
            "decision : STOP"))
        check("changed type: stop", lambda: detect(
            folder, "day_retyped.csv", 1, "retyped : customer_id", "decision : STOP"))
        check("accept writes version 2", lambda: accept(folder))
        check("task two: empty values", lambda: nulls(answers, schema))
    print(sum(results), "of", len(results), "passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
