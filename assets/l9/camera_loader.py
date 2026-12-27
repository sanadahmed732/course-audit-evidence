# Writes the program the camera shows in the last part of lecture nine. Run it from anywhere,
# off camera. The token in it is fake on purpose. Screen output is ASCII only.
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "order-loader"

if not (PROJECT / "scripts").is_dir():
    print("STOPPED: there is no order-loader project beside this file.")
    raise SystemExit(1)

body = (ROOT / "loader_body.py").read_text(encoding="utf-8")
(PROJECT / "load_orders.py").write_text(body, encoding="ascii", newline="\n")
print("Ready to record")
