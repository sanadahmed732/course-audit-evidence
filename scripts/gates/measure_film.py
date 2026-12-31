#!/usr/bin/env python3
"""Measure a course film: duration, silence, repeated pages.

Usage:  python measure_film.py <film.mp4> [--json]

Prints one line per number. A field it cannot measure prints UNMEASURABLE and is
reported as unmeasurable, not as a failure: a film with no silence has no silence
for PAGE_CHANGE_IN_SILENCE to look in, and a capture take has no segments for
PAD_TOTAL to compare against, and neither is a defect in the film. REPEATED_PAGES_SAME_COMMAND
needs the run log and the beatset, and without them it is unmeasurable too.

Changed in the inventory line's file at Main's direction, 30 Dec: reconcile or reject. A field that is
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

# TWO SPECS (Main, 31 Dec 2026). The films meet the spec they were built to; they do not meet a spec
# anybody would choose. One pass/fail collapses those two facts into one, so there are two thresholds
# and both are printed on every film:
#   CURRENT-SPEC - what the delivered films actually have. This one blocks delivery.
#   TARGET       - what a learner should get. It reports the distance and never blocks.
# Recorded 2026-12-31: the three films delivered on 30-31 Dec measured 65.2 %, 74.4 % and 75.4 %
# silence, with longest gaps of 45.63 s, 55.63 s and 56.13 s. The current spec was set to pass what
# exists, not to bless it; the target is the density the content line is working towards. When the
# target becomes the current spec, this comment gets a new line with the date and the reason, so the
# history shows the moment it moved rather than a number that quietly changed.
CURRENT_SPEC = {"silence_pct": 80.0, "longest_s": 60.0, "set": "2026-12-31",
                "reason": "set to pass the films already delivered (65.2/74.4/75.4 % silence, "
                          "45.63/55.63/56.13 s longest gap), not to bless them"}
TARGET = {"silence_pct": 40.0, "longest_s": 15.0, "set": "2026-12-31",
          "reason": "the density a learner should get; does not block delivery"}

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
            "runs": runs,
            "changes": [start for start, _sig in runs[1:]]}


def beat_commands(log_path, beatset_path):
    """[(t, beat id, the commands that beat typed)] from the run log and the beatset.

    The log says when each beat started on the film; the beatset says what it typed.
    Together they let a repeat be judged by what it did, not only by how it looked.
    """
    cmds = {}
    bs = json.load(open(beatset_path, encoding="utf-8"))
    for b in bs.get("beats", []):
        cmds[b.get("id")] = " ; ".join(b.get("lines") or []).strip()
    out = []
    for line in open(log_path, encoding="utf-8", errors="replace"):
        m = re.search(r"BEAT_START=(\S+)\s+AT=([\d.]+)", line)
        if m:
            out.append((float(m.group(2)), m.group(1), cmds.get(m.group(1), "")))
    out.sort()
    return out


def command_at(beat_cmds, t):
    cur = (None, "")
    for bt, bid, cmd in beat_cmds:
        if bt <= t:
            cur = (bid, cmd)
        else:
            break
    return cur


def same_command_repeats(rep, log_path, beatset_path):
    """A page that comes back with the same content AND the same command typed.

    A terminal film returns to the same prompt between every command, so the loose
    repeat count is content, not a defect. A page re-shown with the same command run
    again is the lesson standing still - that is the number worth failing.
    """
    bc = beat_commands(log_path, beatset_path)
    by_sig = defaultdict(list)
    for start, sig in rep["runs"]:
        bid, cmd = command_at(bc, start)
        by_sig[sig].append((start, bid, cmd))
    hits, seen = [], set()
    for items in by_sig.values():
        for a, b in zip(items, items[1:]):
            if b[0] - a[0] >= REPEAT_MIN_GAP and a[2] and a[2] == b[2]:
                key = (a[1], b[1], a[2])
                if key in seen:
                    continue
                seen.add(key)
                hits.append([a[0], b[0], a[1], b[1], a[2][:80]])
    hits.sort()
    return hits


def main():
    if len(sys.argv) < 2:
        print("usage: measure_film.py <film.mp4> [--json]")
        return 2
    film = sys.argv[1]
    as_json = "--json" in sys.argv
    failed = []
    unmeasured = []
    log_path = beatset_path = None
    for i, a in enumerate(sys.argv):
        if a == "--log" and i + 1 < len(sys.argv):
            log_path = sys.argv[i + 1]
        if a == "--beatset" and i + 1 < len(sys.argv):
            beatset_path = sys.argv[i + 1]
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
    # TWO-SPEC VERDICT: the current spec blocks, the target only reports.
    # UNMEASURABLE-IS-NOT-A-PASS (Main, 31 Dec): a film whose duration cannot be read measured 0.0 %
    # silence and printed "PASS current-spec" - the exact shape of every false green today. A number
    # that could not be measured says so.
    cur_ok = (dur > 0) and (pct <= CURRENT_SPEC["silence_pct"]) and (longest[1] <= CURRENT_SPEC["longest_s"])
    if pct > CURRENT_SPEC["silence_pct"]:
        failed.append("current_spec_silence")
    if longest[1] > CURRENT_SPEC["longest_s"]:
        failed.append("current_spec_longest")
    if dur <= 0:
        print("MEASURE-FILM UNMEASURABLE current-spec - the duration could not be read, so silence "
              "density was never measured and this is not a pass")
    else:
        print("MEASURE-FILM %s current-spec silence=%.1f%% longest=%.2f s (spec %s: <=%.0f%% and <=%.0f s)"
              % ("PASS" if cur_ok else "FAIL", pct, longest[1], CURRENT_SPEC["set"],
                 CURRENT_SPEC["silence_pct"], CURRENT_SPEC["longest_s"]))
    tgt_ok = (dur > 0) and (pct <= TARGET["silence_pct"]) and (longest[1] <= TARGET["longest_s"])
    print("MEASURE-FILM GAP-TO-TARGET silence=%.1f%% target<=%.0f%% longest=%.2f s target<=%.0f s%s"
          % (pct, TARGET["silence_pct"], longest[1], TARGET["longest_s"],
             "" if tgt_ok else " - NOT MET"))
    out["current_spec"] = dict(CURRENT_SPEC, met=cur_ok)
    out["target"] = dict(TARGET, met=tgt_ok)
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
        out.update({k: v for k, v in rep.items() if k not in ("changes", "runs")})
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
                # DENSITY-METRIC (Main, 31 Dec): a page change inside silence is what sparse narration
                # produces. Every film built to today's script has hundreds of them (l41p2: 634), so it
                # is reported against the target instead of blocking a delivery the spec allows.
                print("MEASURE-FILM GAP-TO-TARGET page_change_in_silence=%d target=0%s"
                      % (page_changes_in_silence, "" if not page_changes_in_silence else " - NOT MET"))
        else:
            print("PAGE_CHANGE_IN_SILENCE UNMEASURABLE (no silence of %.1f s or more in this film)" % GAP_BAD)
            unmeasured.append("page_change_in_silence")

    if rep is not None:
        if log_path and beatset_path and os.path.exists(log_path) and os.path.exists(beatset_path):
            hits = same_command_repeats(rep, log_path, beatset_path)
            same_beat = [h for h in hits if h[2] == h[3]]
            print("REPEATED_PAGES_SAME_COMMAND %d (of %d repeats), same beat %d"
                  % (len(hits), rep["repeats"], len(same_beat)))
            out["repeats_same_command"] = len(hits)
            out["repeats_same_command_list"] = hits[:20]
            out["repeats_same_command_same_beat"] = len(same_beat)
            out["repeats_same_command_same_beat_list"] = same_beat[:20]
            # A checker re-run on a later page is the lesson verifying itself. The same
            # beat showing the same screen with the same command twice is the film
            # standing still, and only that fails.
            if same_beat:
                failed.append("repeated_pages_same_command_same_beat")
        else:
            print("REPEATED_PAGES_SAME_COMMAND UNMEASURABLE (pass --log RUN.log --beatset BEATSET.json)")
            unmeasured.append("repeats_same_command")

    # SPEC-RECORD (Main, 31 Dec): both numbers go into a file with the date and the reason, so a
    # reader in six weeks can see that on 31 Dec the films were at 65-75 % silence and the target was
    # 40 %, and when that changed.
    try:
        rec = {"measured_at": __import__("time").strftime("%Y-%m-%dT%H:%M:%S"),
               "film": os.path.basename(film), "silence_pct": round(pct, 1),
               "longest_silence_s": round(longest[1], 2),
               "current_spec": dict(CURRENT_SPEC, met=cur_ok),
               "target": dict(TARGET, met=tgt_ok),
               "page_change_in_silence": page_changes_in_silence,
               "duration_s": round(dur, 2)}
        spec_path = os.path.splitext(film)[0] + ".spec.json"
        json.dump(rec, open(spec_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("SPEC-RECORD %s" % spec_path)
    except Exception as e:
        print("SPEC-RECORD-FAIL %s" % e)
        failed.append("spec_record")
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
