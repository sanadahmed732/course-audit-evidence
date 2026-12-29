#!/usr/bin/env python3
"""seg_audio.py - refuse a build whose segments carry no usable sound.

Main, 29 Dec, from lecture 22: the merged film came out 75.7 percent silent with one 168.28 s
stretch, and every earlier check passed it because they all looked at the screen, never at the
sound. The silence there is not digital zeros: it is a noise bed around -35 dB, so a gate that only
looks for zeros, or only measures at -50 dB, calls the film clean.

Rules, per segment, before anything is joined:
  1. the file has an audio stream
  2. mean volume is above -40 dB
  3. no more than half the segment is silence at -40 dB
  4. the segment's mean is not far below the run's median: a -35 dB bed next to -20 dB narration is
     a hole even though it is above -40 dB, and rule 2 alone would pass it

usage:
  seg_audio.py <segdir>                 every video file in the directory
  seg_audio.py <cfg.json>               the cfg build_par writes (segdir, cues[].seg)
Every segment's mean volume is printed, not just pass or fail.
Exit 1 on any failing segment, naming it and the reason.
"""
import json
import os
import re
import statistics
import subprocess
import sys

MEAN_FLOOR_DB = -40.0
SILENCE_DB = '-40dB'
MAX_SILENT_FRACTION = 0.5
RELATIVE_DROP_DB = 8.0
EXTS = ('.mp4', '.mkv', '.mov', '.m4v')


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)


def has_audio(path):
    r = sh('ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "%s"' % path)
    return bool(r.stdout.strip())


def mean_db(path):
    r = sh('ffmpeg -v info -i "%s" -vn -af volumedetect -f null - 2>&1' % path)
    m = re.search(r'mean_volume: (-?[0-9.]+) dB', r.stdout + r.stderr)
    return float(m.group(1)) if m else None


def silence_stats(path):
    r = sh('ffmpeg -v info -i "%s" -vn -af silencedetect=noise=%s:d=0.3 -f null - 2>&1'
           % (path, SILENCE_DB))
    txt = r.stdout + r.stderr
    starts = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', txt)]
    ends = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', txt)]
    fd = None
    m = re.search(r'Duration: (\d+):(\d+):([0-9.]+)', txt)
    if m:
        fd = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    total = 0.0
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else (fd if fd else s)
        total += max(0.0, e - s)
    return fd, total


def segments(arg):
    if arg.lower().endswith('.json'):
        cfg = json.load(open(arg, encoding='utf-8'))
        out = []
        for c in cfg.get('cues') or []:
            seg = c.get('seg')
            if seg:
                out.append(seg if os.path.isabs(seg) else os.path.join(cfg.get('segdir', ''), seg))
        if not out and cfg.get('segdir'):
            return segments(cfg['segdir'])
        return out
    return [os.path.join(arg, f) for f in sorted(os.listdir(arg)) if f.lower().endswith(EXTS)]


def main():
    if len(sys.argv) < 2:
        print('usage: seg_audio.py <segdir|cfg.json>')
        return 2
    segs = segments(sys.argv[1])
    if not segs:
        print('SEG-AUDIO no segments found in %s' % sys.argv[1])
        return 1

    measured = []
    for s in segs:
        if not os.path.exists(s):
            measured.append((s, None, None, None, 'MISSING'))
            continue
        if not has_audio(s):
            measured.append((s, None, None, None, 'NO-AUDIO-STREAM'))
            continue
        db = mean_db(s)
        if db is None:
            measured.append((s, None, None, None, 'UNMEASURABLE'))
            continue
        fd, silent = silence_stats(s)
        measured.append((s, db, fd, silent, None))

    known = [m[1] for m in measured if m[1] is not None]
    median = statistics.median(known) if known else None

    bad = []
    for s, db, fd, silent, err in measured:
        name = os.path.basename(s)
        if err:
            bad.append('%s %s' % (err, name))
            print('%-28s %-16s -' % (name, err))
            continue
        frac = (silent / fd) if (fd and fd > 0) else 0.0
        print('%-28s mean=%6.1f dB  silent=%.0f%% of %.2fs' % (name, db, frac * 100, fd or 0))
        if db <= MEAN_FLOOR_DB:
            bad.append('SILENT %s (mean %.1f dB)' % (name, db))
        if frac > MAX_SILENT_FRACTION:
            bad.append('MOSTLY-SILENT %s (%.0f%% silence at %s)' % (name, frac * 100, SILENCE_DB))
        if median is not None and db <= median - RELATIVE_DROP_DB:
            bad.append('QUIETER-THAN-THE-RUN %s (mean %.1f dB, run median %.1f dB)' % (name, db, median))

    print('SEG-AUDIO segments=%d median=%s bad=%d %s'
          % (len(segs), ('%.1f dB' % median) if median is not None else 'n/a', len(bad),
             'FAIL' if bad else 'pass'))
    for b in bad[:40]:
        print(b)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
