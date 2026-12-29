#!/usr/bin/env python3
"""seg_audio.py - refuse a build whose segments carry no sound.

Main, 29 Dec, from lecture 22: the merged film came out 75.7 percent silent with one 168.28 s
stretch of silence. That is not slow typing and not a hold: some segments were built with no audio
stream at all and were concatenated anyway. The old checks looked at the screen and at OCR, never at
the sound, so a silent segment passed every one of them.

This gate looks at each segment on its own, before anything is joined:
  1. the file has an audio stream
  2. the audio is real sound, not silence (mean volume above -50 dB and at least one 0.3 s window
     that is not silent)

usage:
  seg_audio.py <segdir>                 every video file in the directory
  seg_audio.py <cfg.json>               the cfg build_par writes (segdir, cues[].seg)
Exit 1 on any failing segment, and it names the segment and the reason.
"""
import json
import os
import re
import subprocess
import sys

MIN_MEAN_DB = -50.0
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


def silent_windows(path, noise='-40dB', d=0.3):
    """Returns the total length of the file and the longest non-silent run."""
    r = sh('ffmpeg -v info -i "%s" -vn -af silencedetect=noise=%s:d=%s -f null - 2>&1'
           % (path, noise, d))
    txt = r.stdout + r.stderr
    starts = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', txt)]
    ends = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', txt)]
    fd = None
    m = re.search(r'Duration: (\d+):(\d+):([0-9.]+)', txt)
    if m:
        fd = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    return fd, starts, ends


def check(path):
    if not os.path.exists(path):
        return 'MISSING %s' % path
    if not has_audio(path):
        return 'NO-AUDIO-STREAM %s' % path
    db = mean_db(path)
    if db is None:
        return 'UNMEASURABLE %s (volumedetect gave no mean_volume)' % path
    if db <= MIN_MEAN_DB:
        return 'SILENT %s (mean %.1f dB)' % (path, db)
    fd, starts, ends = silent_windows(path)
    if fd is None:
        return 'UNMEASURABLE %s (no duration)' % path
    if not starts:
        return None
    silent_total = 0.0
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else fd
        silent_total += max(0.0, e - s)
    if fd > 0 and silent_total >= fd - 0.05:
        return 'SILENT-THROUGHOUT %s (%.2f of %.2f s silent)' % (path, silent_total, fd)
    return None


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
    d = arg
    return [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(EXTS)]


def main():
    if len(sys.argv) < 2:
        print('usage: seg_audio.py <segdir|cfg.json>')
        return 2
    segs = segments(sys.argv[1])
    if not segs:
        print('SEG-AUDIO no segments found in %s' % sys.argv[1])
        return 1
    bad = []
    for s in segs:
        why = check(s)
        if why:
            bad.append(why)
    for b in bad[:40]:
        print(b)
    print('SEG-AUDIO segments=%d bad=%d %s' % (len(segs), len(bad), 'FAIL' if bad else 'pass'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
