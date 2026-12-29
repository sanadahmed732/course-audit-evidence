# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts unfinished answers in the project of lecture one. Copy it into /c/course/01, then:
#   python camera_setup.py 1   for cue 28
#   python camera_setup.py 2   for cue 1-P19
# Screen output is ASCII only.
import platform
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDERS = HERE / "data" / "orders.csv"
RIGHT = "CA-2011-131002,2013-09-07,17,Paid"

if len(sys.argv) != 2 or sys.argv[1] not in ("1", "2"):
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not ORDERS.exists():
    print("STOPPED: data/orders.csv is not here. Record cue 26 first.")
    sys.exit(1)

if sys.argv[1] == "1":
    text = f'print("Folder : C:/course/01")\nprint("Python : {platform.python_version()}")\n'
    (HERE / "scripts" / "second_file.py").write_text(text, encoding="ascii", newline="\n")
else:
    text = ORDERS.read_text(encoding="ascii")
    if RIGHT not in text:
        print("STOPPED: the quantity of CA-2011-131002 is not 17 now.")
        sys.exit(1)
    ORDERS.write_text(text.replace(RIGHT, RIGHT.replace(",17,", ",20,")), encoding="ascii", newline="\n")
    subprocess.run([sys.executable, str(HERE / "scripts" / "check_orders.py")], check=True, stdout=subprocess.DEVNULL)
    help_text = (f"System : {platform.system()} {platform.release()}\nVersion : {platform.python_version()}\n"
                 "Command : python scripts/check_orders.py\nResult : No such file or directory\n")
    (HERE / "logs" / "help.txt").write_text(help_text, encoding="ascii", newline="\n")
print("Ready to record")