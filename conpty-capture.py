"""Drive a real Windows console through ConPTY and capture banner, prompts,
typed input and output verbatim.

Spawns cmd.exe in a pseudo-console, feeds the lines of a script file, and writes
everything the console showed to a transcript. Because the child sees a real
console, Python prints its banner, its >>> and ... prompts, and its echo of typed
input exactly as a learner's window would.

Requires pywinpty (pip install pywinpty) on Windows.

Usage:
  python conpty-capture.py --script cmds\\lecture03-repl.txt \
      --workdir C:\\course --out evidence\\lecture03-repl.txt

This script has NOT been run on Windows yet. Treat the first run as a test.
"""
import argparse
import os
import re as _re
import queue
import subprocess
import sys
import threading
import time

try:
    from winpty import PtyProcess
except ImportError:
    sys.exit("pywinpty is not installed: pip install pywinpty")



CSI = _re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
OSC = _re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")


def clean(text):
    """Render the transcript the way a terminal would show it.

    Removes OSC and CSI control sequences and the bracketed-paste toggles a
    console emits around every prompt. Nothing else is changed: the raw file is
    written alongside this one, so the original bytes are preserved.
    """
    text = OSC.sub("", text)
    text = CSI.sub("", text)
    text = text.replace("\x1b[?2004h", "").replace("\x1b[?2004l", "")
    text = _re.sub(r"\x1b\][^\n]*?\x07", "", text)
    text = "".join(ch for ch in text if ch in "\n\r\t" or ord(ch) >= 32)
    return text


class Console:
    def __init__(self, cmd, cols, rows):
        self.proc = PtyProcess.spawn(cmd, dimensions=(rows, cols))
        self.q = queue.Queue()
        self.alive = True
        self.t = threading.Thread(target=self._reader, daemon=True)
        self.t.start()

    def _reader(self):
        while True:
            try:
                chunk = self.proc.read(4096)
            except EOFError:
                break
            except Exception:
                break
            if not chunk:
                break
            self.q.put(chunk)
        self.alive = False

    def drain(self, settle=0.6, limit=20.0):
        """Collect output until nothing new arrives for `settle` seconds."""
        out = []
        deadline = time.time() + limit
        last = time.time()
        while time.time() < deadline:
            try:
                chunk = self.q.get(timeout=0.05)
            except queue.Empty:
                if out and time.time() - last >= settle:
                    break
                if not self.alive and self.q.empty():
                    break
                continue
            out.append(chunk)
            last = time.time()
        return "".join(out)

    def send(self, line, settle=0.6):
        self.proc.write(line + "\r\n")
        return self.drain(settle=settle)

    def close(self):
        try:
            self.proc.write("exit\r\n")
            time.sleep(0.3)
        except Exception:
            pass
        try:
            self.proc.terminate()
        except Exception:
            pass


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True, help="one input line per file line; # lines are comments")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workdir", default=None, help="directory to cd into before typing anything")
    ap.add_argument("--cols", type=int, default=120)
    ap.add_argument("--rows", type=int, default=40)
    ap.add_argument("--settle", type=float, default=0.7)
    args = ap.parse_args()

    with open(args.script, encoding="utf-8") as f:
        raw_lines = f.read().split("\n")
    lines = []
    for raw in raw_lines:
        line = raw.rstrip("\r")
        if line.strip() == "<BLANK>":
            lines.append("")
        elif line.strip() and not line.lstrip().startswith("#"):
            lines.append(line)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    transcript = []

    header = []
    for label, cmd in (
        ("ver", ["cmd", "/c", "ver"]),
        ("python --version", ["python", "--version"]),
        ("where python", ["where", "python"]),
        ("where py", ["where", "py"]),
        ("pywinpty", [sys.executable, "-c", "import winpty, importlib.metadata as m; print(m.version('pywinpty'))"]),
    ):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            header.append(f"[{label}] {(r.stdout or r.stderr).strip()}")
        except Exception as e:
            header.append(f"[{label}] ERROR {e}")
    header.append(f"[executable] {sys.executable}")
    header.append(f"[columns x rows] {args.cols} x {args.rows}")
    transcript.append("=== header ===")
    transcript.extend(header)
    transcript.append("")
    transcript.append("=== console transcript (as displayed) ===")

    console = Console("cmd.exe", args.cols, args.rows)
    transcript.append(console.drain(settle=1.5))

    if args.workdir:
        transcript.append(console.send(f'cd /d "{args.workdir}"', settle=args.settle))

    for line in lines:
        transcript.append(console.send(line, settle=args.settle))

    transcript.append(console.drain(settle=1.0))
    console.close()
    transcript.append("")
    transcript.append("=== end of transcript ===")

    text = "".join(transcript)
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    clean_path = args.out.replace(".txt", "") + ".clean.txt"
    with open(clean_path, "w", encoding="utf-8", newline="") as f:
        f.write(clean(text))
    print(text)
    print(f"[raw written] {args.out}")
    print(f"[rendered written] {clean_path}")
    print(f"[written] {args.out}")


if __name__ == "__main__":
    main()
