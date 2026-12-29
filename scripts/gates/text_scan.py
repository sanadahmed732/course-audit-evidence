#!/usr/bin/env python3
"""Scan a capture take for what the film would show, before any build.

Usage:
  text_scan.py <take.mp4> <outdir> [crop] [fps]

A take can pass TAKE-HEALTH, sync_gate and measure_film and still show a traceback: those gates read
the log and the timing, never the pixels. Lecture 11 part one carried
`ModuleNotFoundError: No module named 'readers'` on screen for over a minute and every gate passed
it. This reads the screen itself.

crop defaults to the terminal box of a one-window take (1680:640:120:190 in a 1920x1080 frame);
a two-window take uses 1896:738:8:31.

It reads the frames with OCR (as-is and negated, so a dark terminal on a light page still reads)
and reports, with timestamps:
  - ERRORS: shell or python error text inside the terminal box
  - GUIOPEN-FAIL: a line saying the editor open did not land (Untitled pages)
  - UNREAD: frames where nothing could be read (a black or empty page)
The verdict is FAIL if any error or GUIOPEN failure is found.

Exit 0 = clean, 1 = something on screen, 2 = could not run.
"""
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ERROR_PATTERNS = [
    "Traceback (most recent call last)",
    "SyntaxError",
    "IndentationError",
    "ModuleNotFoundError",
    "NameError",
    "TypeError",
    "ValueError:",
    "command not found",
    "No such file or directory",
    "psql: error",
    "ERROR:",
    "FATAL:",
    "does not exist",
    "Permission denied",
    "fatal: not a git repository",
    "STOPPED:",
]
GUIOPEN_PATTERN = "GUIOPEN exists=False"


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    take, outdir = sys.argv[1], sys.argv[2]
    crop = sys.argv[3] if len(sys.argv) > 3 else "1680:640:120:190"
    fps = sys.argv[4] if len(sys.argv) > 4 else "1"
    if "/" in fps:
        a, b = fps.split("/", 1)
        step = float(a) / float(b)          # ffmpeg accepts 1/2; the timestamp maths needs 0.5
    else:
        step = float(fps)
    frames = os.path.join(outdir, "f")
    neg = os.path.join(outdir, "n")
    cache = os.path.join(outdir, "txt")
    for d in (frames, neg, cache):
        os.makedirs(d, exist_ok=True)

    if not os.listdir(frames):
        r = sh(["ffmpeg", "-y", "-i", take, "-vf", "fps=%s,crop=%s" % (fps, crop), "-q:v", "2",
                os.path.join(frames, "%05d.png")])
        if r.returncode != 0:
            print("ffmpeg failed: " + r.stderr[-500:])
            return 2
    if not os.listdir(neg):
        sh(["ffmpeg", "-y", "-i", take, "-vf", "fps=%s,crop=%s,negate" % (fps, crop), "-q:v", "2",
            os.path.join(neg, "%05d.png")])

    files = sorted(os.listdir(frames))

    def one(f):
        c1 = os.path.join(cache, f + ".a.txt")
        c2 = os.path.join(cache, f + ".b.txt")
        if os.path.exists(c1) and os.path.exists(c2):
            return (open(c1, encoding="utf-8", errors="replace").read(),
                    open(c2, encoding="utf-8", errors="replace").read())
        t1 = sh(["tesseract", os.path.join(frames, f), "-", "--psm", "6"]).stdout
        t2 = sh(["tesseract", os.path.join(neg, f), "-", "--psm", "6"]).stdout
        open(c1, "w", encoding="utf-8").write(t1)
        open(c2, "w", encoding="utf-8").write(t2)
        return t1, t2

    with ThreadPoolExecutor(max_workers=int(os.environ.get("W", "3"))) as ex:
        texts = list(ex.map(one, files))

    errors, guifail, unread = [], [], 0
    for f, (t1, t2) in zip(files, texts):
        both = t1 + "\n" + t2
        at = (int(f.split(".")[0]) - 1) / float(step)
        if not t1.strip() and not t2.strip():
            unread += 1
        for p in ERROR_PATTERNS:
            if p in both:
                line = [l for l in both.splitlines() if p in l]
                errors.append((at, p, line[0][:160] if line else ""))
        if GUIOPEN_PATTERN in both or re.search(r"GUIOPEN\s+exists\s*=\s*False", both):
            guifail.append((at, "GUIOPEN exists=False"))

    print("TAKECHECK %s" % take)
    print("frames=%d fps=%s crop=%s unread=%d" % (len(files), fps, crop, unread))
    print("errors=%d guiopen-fail=%d" % (len(errors), len(guifail)))
    for at, p, line in errors[:40]:
        print("  ERR t=%.1fs %s | %s" % (at, p, line))
    for at, p in guifail[:20]:
        print("  GUI t=%.1fs %s" % (at, p))
    if errors or guifail:
        print("TAKECHECK=FAIL")
        return 1
    print("TAKECHECK=OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
