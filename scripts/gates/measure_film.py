#!/usr/bin/env python3
"""Measure a course film: duration, silence, repeated pages.

Usage:  python measure_film.py <film.mp4> [--json]

Prints one line per number. A field it cannot measure prints UNMEASURABLE and is
reported as unmeasurable, not as a failure: a film with no silence has no silence
for PAGE_CHANGE_IN_SILENCE to look in, and a capture take has no segments for
PAD_TOTAL to compare against, and neither is a defect in the film. A field that is
measured and out of bounds - a page change inside a real silence, a duration that
cannot be read, pages that cannot be sampled - fails the film and the script exits
non-zero.

Main, 30 Dec: "a thing that cannot be measured yet is not a failure, and 'I cannot
answer' is not 'the answer is bad'." Before this, a clean zero-silence film exited
FAILED on PAGE_CHANGE_IN_SILENCE alone, and a measured page change inside silence
was printed but never failed anything.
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
    # -vn: the silence pass only needs the audio graph; decoding the video too made this
    # gate the slowest step on a 500 s film. Same threshold, same 0.5 s minimum.
    r = run(["ffmpeg", "-v", "info", "-i", film, "-vn", "-af",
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
    unmeasured = []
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
    # PAD-VS-SILENCE (Main, 30 Dec): one number does not say whether the silence is fill the build
    # added or waiting the take filmed. normalize.json knows the fill; report both.
    norm = None
    for a in sys.argv[2:]:
        if a.endswith('normalize.json') and os.path.exists(a):
            norm = a
    if norm:
        rows = json.load(open(norm))
        pad = sum(float(r['pad'][1:-1]) for r in rows if isinstance(r, dict) and 'pad' in r)
        print("PAD_TOTAL %.2f s" % pad)
        print("PAD_PCT %.1f %%" % ((100.0 * pad / dur) if dur else 0.0))
        print("SILENCE_MINUS_PAD %.1f %%" % (pct - ((100.0 * pad / dur) if dur else 0.0)))
    else:
        print("PAD_TOTAL UNMEASURABLE (pass <segdir>/normalize.json as the second argument)")
        unmeasured.append("pad_total")
    print("SILENCE_GAPS_OVER_2S %d" % len(bad))
    print("LONGEST_SILENCE %.2f s at %.2f s" % (longest[1], longest[0]))
    print("LONGEST_SILENCE_IN_SEGMENT %.2f s at %.2f s" % (longest[1], longest[0]))
    out.update({"silence_total_s": round(total, 1), "silence_pct": round(pct, 1),
                "gaps_over_2s": len(bad),
                "longest_silence_s": round(longest[1], 2),
                "longest_silence_at_s": round(longest[0], 2),
                "gaps_over_2s_list": [[round(a, 1), round(b, 2)] for a, b in bad]})

    # PAGE_CHANGE_IN_SILENCE (Main, 29 Dec): lecture 7 turned the screen for 32 s with the voice
    # silent. Main, 30 Dec: the silence rule is one rule - nothing 2 s or longer - so a natural pause
    # between two sentences no longer fails a cut. A cut inside a silence of GAP_BAD or more is that
    # defect, measured on the
    # finished film: the picture moves while nothing is being said.
    page_changes_in_silence = None
    rep = repeated_pages(film)
    if rep is None:
        print("REPEATED_PAGES UNMEASURABLE")
        failed.append("repeated_pages")
    else:
        print("REPEATED_PAGES %d (of %d pages)" % (rep["repeats"], rep["pages"]))
        out.update({k: v for k, v in rep.items() if k != "changes"})
        if gaps and rep.get("changes") is not None:
            hits = []
            for t_change in rep["changes"]:
                for gs, glen in gaps:
                    if glen >= GAP_BAD and gs <= t_change <= gs + glen:
                        hits.append([t_change, round(gs, 2), round(glen, 2)])
                        break
            page_changes_in_silence = len(hits)
            print("PAGE_CHANGE_IN_SILENCE %d" % page_changes_in_silence)
            out["page_change_in_silence"] = page_changes_in_silence
            out["page_change_in_silence_list"] = hits[:20]
            if page_changes_in_silence:
                failed.append("page_change_in_silence")
        else:
            print("PAGE_CHANGE_IN_SILENCE UNMEASURABLE (no silence of %.1f s or more in this film)" % GAP_BAD)
            unmeasured.append("page_change_in_silence")

    out["unmeasurable"] = unmeasured
    if as_json:
        print(json.dumps(out, ensure_ascii=False))
    if failed:
        print("FAILED: %s" % ", ".join(failed))
        return 1
    if unmeasured:
        print("MEASURE-STATUS PASS unmeasurable=%s" % ",".join(unmeasured))
    else:
        print("MEASURE-STATUS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
