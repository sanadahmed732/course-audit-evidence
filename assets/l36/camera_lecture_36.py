"""Recording helper. Off camera only, not for learners.
python camera_lecture_36.py list      show the capture pages
python camera_lecture_36.py p10       put lecture-36 in the state before p10"""
import sys

from start_lecture_36 import HOME, build

# page: (pages whose typed lines are already in the files, note)
TAKES = {
    "p06": ((), "type 1 line in watermark_pull.py"),
    "p10": (("p06",), "type 3 lines in snapshot_diff.py"),
    "p18": (("p06", "p10"), "open data/change_log.jsonl, type nothing in it"),
    "p19": (("p06", "p10"), "type 2 lines in apply_changes.py"),
    "p20": (("p06", "p10", "p19"),
            "same terminal as p19. For a retake: run python apply_changes.py once "
            "off camera, then record"),
    "p24": (("p06", "p10", "p19"), "task_one.py is still empty"),
    "q03": (("p06", "p10", "p19"), "type nothing in the editor"),
    "q10": (("p06", "p10", "p19"), "type 2 lines in detect_schema.py"),
    "q11": (("p06", "p10", "p19", "q10"), "type 1 line in detect_schema.py"),
    "q12": (("p06", "p10", "p19", "q10", "q11"), "type nothing in the editor"),
    "q13": (("p06", "p10", "p19", "q10", "q11"), "type nothing in the editor"),
    "q14": (("p06", "p10", "p19", "q10", "q11"), "type nothing in the editor"),
    "q15": (("p06", "p10", "p19", "q10", "q11"), "schema is at version 1"),
    "q19": (("p06", "p10", "p19", "q10", "q11"), "task_two.py is still empty"),
}

page = sys.argv[1] if len(sys.argv) == 2 else "list"
if page == "list":
    for name, (_, note) in TAKES.items():
        print(name, "-", note)
elif page not in TAKES:
    print("no capture on page", page)
    sys.exit(1)
else:
    filled, note = TAKES[page]
    build(HOME, filled)
    print("ready for", page, "-", note)
    print("folder:", HOME.as_posix())
