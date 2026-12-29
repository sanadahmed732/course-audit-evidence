"""Checks part one. Run it from anywhere: python check_lecture_36.py
Works on a copy, so your files are not changed."""
import copy
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = HERE / "lecture-36"
results = []


def check(name, test):
    try:
        ok, why = bool(test()), "wrong result"
    except NotImplementedError:
        ok, why = False, "not written yet"
    except Exception as error:
        ok, why = False, f"{type(error).__name__}: {error}"
    results.append(ok)
    print("PASS" if ok else "FAIL", "-", name, "" if ok else f"({why})")


def run(folder, script, *args):
    done = subprocess.run([sys.executable, script, *args], cwd=folder,
                          capture_output=True, text=True, encoding="utf-8")
    if done.stderr:
        raise RuntimeError(done.stderr.strip().splitlines()[-1])
    return done.returncode, [" ".join(x.split()) for x in done.stdout.splitlines()]


def load(path):
    spec = importlib.util.spec_from_file_location("answer", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def has(folder, script, *lines):
    out = run(folder, script)[1]
    return all(line in out for line in lines)


def soft_delete(path):
    apply_event = load(path).apply_event
    ali = {"customer_id": "1", "city": "Tanta"}
    ali_moved = {"customer_id": "1", "city": "Cairo"}
    rows = {}
    create = {"op": "c", "key": "1", "before": None, "after": ali}
    delete = {"op": "d", "key": "1", "before": ali, "after": None}
    again = {"op": "c", "key": "1", "before": None, "after": ali_moved}
    kept = copy.deepcopy([create, delete, again])
    apply_event(rows, create)
    first = rows == {"1": {**ali, "is_deleted": False}}
    apply_event(rows, delete)
    second = rows == {"1": {**ali, "is_deleted": True}}
    apply_event(rows, {**delete, "key": "9"})
    third = "9" not in rows
    apply_event(rows, again)
    fourth = rows == {"1": {**ali_moved, "is_deleted": False}}
    return first and second and third and fourth and [create, delete, again] == kept


def main():
    answers = Path(sys.argv[1]) if len(sys.argv) > 1 else HOME / "task_one.py"
    if not HOME.exists():
        print("lecture-36 is missing. Run: python start_lecture_36.py")
        return 1
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp) / "work"
        shutil.copytree(HOME, folder)
        sys.path.insert(0, str(HERE))
        from start_lecture_36 import MONDAY, row
        import json
        start = {"last_pos": 1000, "rows": {r[0]: row(r) for r in MONDAY}}
        (folder / "data/target.json").write_text(json.dumps(start), encoding="utf-8")
        check("watermark pulls customers 2 and 6 only", lambda: has(
            folder, "watermark_pull.py", "rows pulled : 2",
            "customer 2 Karim Adel - Alexandria", "customer 6 Youssef Hany - Zifta"))
        check("snapshot diff finds the insert, the delete, both updates", lambda: has(
            folder, "snapshot_diff.py", "inserted : ['6']",
            "deleted : ['4']", "updated : ['2', '3']"))
        check("first apply: 7 applied, 2 skipped", lambda: has(
            folder, "apply_changes.py", "applied : 7", "skipped : 2", "last pos : 1007"))
        check("second apply changes nothing", lambda: has(
            folder, "apply_changes.py", "applied : 0", "skipped : 9"))
        check("target matches the source", lambda: has(
            folder, "reconcile.py", "result : MATCH"))
    check("task one: soft delete", lambda: soft_delete(answers))
    print(sum(results), "of", len(results), "passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
