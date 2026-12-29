#!/usr/bin/env python3
"""Measure a course film: duration, silence, repeated pages.

Usage:  python measure_film.py <film.mp4> [--json]

Prints one line per number. Any field it cannot measure prints UNMEASURABLE
and the script exits non-zero, so a pipeline cannot pass a film it never measured.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import defaultdict

SILENCE_DB = "-35dB"
SILENCE_MIN = 0.5      # ffmpeg silencedetect minimum gap
GAP_BAD = 2.0          # a gap longer than this is a defect
REPEAT_MIN_GAP = 20.0  # a page counts as repeated only if it returns after this


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def duration(film):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", film])
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def silences(film, dur):
    r = run(["ffmpeg", "-v", "info", "-i", film, "-af",
             "silencedetect=noise=%s:d=%s" % (SILENCE_DB, SILENCE_MIN),
             "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    gaps = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else dur
        gaps.append((s, e - s))
    return gaps


def frame_sig(path):
    """dhash 32x32 plus a 4x4 colour average."""
    from PIL import Image
    im = Image.open(path).convert("L").resize((33, 32))
    px = list(im.get_flattened_data()) if hasattr(im, "get_flattened_data") else list(im.getdata())
    bits = []
    for row in range(32):
        for col in range(32):
            bits.append(1 if px[row * 33 + col] > px[row * 33 + col + 1] else 0)
    h = int("".join(map(str, bits)), 2)
    im2 = Image.open(path).convert("RGB").resize((4, 4))
    px2 = list(im2.get_flattened_data()) if hasattr(im2, "get_flattened_data") else list(im2.getdata())
    colour = tuple(int(v) for p in px2 for v in (p if isinstance(p, tuple) else (p,)))
    return (h, colour)


# Measured on 29/30 Dec: a real page turn moves 3.6-9.7% of the cells of a 160x90 grey frame by more
# than 12 levels; typing moves 0.1%. The bar sits at 2% - twenty times above typing, below the
# smallest page turn seen - so a letter appearing is not a page turn and a page cut always is.
SILENCE_MIN_FOR_PAGE_CHANGE = 1.0   # a cut in half a second of quiet is not the defect
PAGE_DIFF_RATIO = 0.02
PAGE_DIFF_LEVEL = 12


def page_changes(film, fps=2, size=(160, 90)):
    """Times where the whole picture turns, not where a letter appears.

    Two consecutive frames are compared as a coarse grey grid: a change counts only when at least
    PAGE_DIFF_RATIO of the cells move by more than PAGE_DIFF_LEVEL grey levels. Typing changes a
    handful of cells in one line, so it stays below the bar; a page cut changes the whole frame.
    """
    from PIL import Image
    tmp = tempfile.mkdtemp(prefix="pages_")
    r = run(["ffmpeg", "-v", "error", "-i", film, "-vf",
             "fps=%d,scale=%d:%d,format=gray" % (fps, size[0], size[1]),
             "-q:v", "3", os.path.join(tmp, "p%05d.jpg")])
    if r.returncode != 0:
        return None
    files = sorted(f for f in os.listdir(tmp) if f.endswith(".jpg"))
    prev, changes = None, []
    n = size[0] * size[1]
    for i, f in enumerate(files):
        px = list(Image.open(os.path.join(tmp, f)).convert("L").getdata())
        if prev is not None:
            moved = sum(1 for a, b in zip(px, prev) if abs(a - b) > PAGE_DIFF_LEVEL)
            if moved >= PAGE_DIFF_RATIO * n:
                changes.append(round(i / float(fps), 2))
        prev = px
        try:
            os.remove(os.path.join(tmp, f))
        except OSError:
            pass
    try:
        os.rmdir(tmp)
    except OSError:
        pass
    return changes


def repeated_pages(film):
    """Group 1 fps frames into pages, then count pages that come back after REPEAT_MIN_GAP."""
    from PIL import Image  # noqa: F401  (fail early if missing)
    tmp = tempfile.mkdtemp(prefix="measure_")
    r = run(["ffmpeg", "-v", "error", "-i", film, "-vf", "fps=1,scale=320:-1",
             "-q:v", "5", os.path.join(tmp, "f%05d.jpg")])
    if r.returncode != 0:
        return None
    files = sorted(f for f in os.listdir(tmp) if f.endswith(".jpg"))
    sigs = [frame_sig(os.path.join(tmp, f)) for f in files]
    runs = []  # (start_second, signature) per page run
    for i, s in enumerate(sigs):
        if runs and runs[-1][1] == s:
            continue
        runs.append((i, s))
    seen = defaultdict(list)
    for start, sig in runs:
        seen[sig].append(start)
    repeats = 0
    for starts in seen.values():
        for i in range(1, len(starts)):
            if starts[i] - starts[i - 1] >= REPEAT_MIN_GAP:
                repeats += 1
    for f in files:
        try:
            os.remove(os.path.join(tmp, f))
        except OSError:
            pass
    try:
        os.rmdir(tmp)
    except OSError:
        pass
    return {"pages": len(runs), "repeats": repeats,
            "changes": [start for start, _sig in runs[1:]]}


def main():
    if len(sys.argv) < 2:
        print("usage: measure_film.py <film.mp4> [--json]")
        return 2
    film = sys.argv[1]
    as_json = "--json" in sys.argv
    failed = []
    out = {"film": os.path.basename(film)}

    dur = duration(film)
    if dur is None:
        print("DURATION UNMEASURABLE")
        failed.append("duration")
        dur = 0.0
    else:
        print("DURATION %.2f s" % dur)
    out["duration_s"] = dur

    gaps = silences(film, dur) if dur else []
    total = sum(g[1] for g in gaps)
    pct = (100.0 * total / dur) if dur else 0.0
    bad = [g for g in gaps if g[1] > GAP_BAD]
    longest = max(gaps, key=lambda g: g[1]) if gaps else (0.0, 0.0)
    print("SILENCE_PCT %.1f %%" % pct)
    print("SILENCE_GAPS_OVER_2S %d" % len(bad))
    print("LONGEST_SILENCE %.2f s at %.2f s" % (longest[1], longest[0]))
    print("LONGEST_SILENCE_IN_SEGMENT %.2f s at %.2f s" % (longest[1], longest[0]))
    out.update({"silence_total_s": round(total, 1), "silence_pct": round(pct, 1),
                "gaps_over_2s": len(bad),
                "longest_silence_s": round(longest[1], 2),
                "longest_silence_at_s": round(longest[0], 2),
                "gaps_over_2s_list": [[round(a, 1), round(b, 2)] for a, b in bad]})

    # PAGE_CHANGE_IN_SILENCE (Main, 29 Dec): lecture 7 turned the screen for 32 s with the voice
    # silent. A cut that lands inside a silence longer than 0.5 s is that defect, measured on the
    # finished film: the picture moves while nothing is being said.
    page_changes_in_silence = None
    rep = repeated_pages(film)
    if rep is None:
        print("REPEATED_PAGES UNMEASURABLE")
        failed.append("repeated_pages")
    else:
        print("REPEATED_PAGES %d (of %d pages)" % (rep["repeats"], rep["pages"]))
        out.update({k: v for k, v in rep.items() if k != "changes"})
        changes = page_changes(film)
        if changes is None:
            print("PAGE_CHANGE_IN_SILENCE UNMEASURABLE")
            failed.append("page_change_in_silence")
        elif gaps:
            hits = []
            for t_change in changes:
                for gs, glen in gaps:
                    if glen > SILENCE_MIN_FOR_PAGE_CHANGE and gs <= t_change <= gs + glen:
                        hits.append([t_change, round(gs, 2), round(glen, 2)])
                        break
            page_changes_in_silence = len(hits)
            print("PAGE_CHANGE_IN_SILENCE %d" % page_changes_in_silence)
            out["page_change_in_silence"] = page_changes_in_silence
            out["page_changes_total"] = len(changes)
            out["page_change_in_silence_list"] = hits[:20]
        else:
            print("PAGE_CHANGE_IN_SILENCE UNMEASURABLE")
            failed.append("page_change_in_silence")

    if as_json:
        print(json.dumps(out, ensure_ascii=False))
    if failed:
        print("FAILED: %s" % ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
