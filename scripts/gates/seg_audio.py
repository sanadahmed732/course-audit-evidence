#!/usr/bin/env python3
"""seg_audio.py - refuse a build whose segments do not play their own narration.

Main, 29 Dec, from lecture 22: the merged film came out 75.7 percent silent with one 168.28 s
stretch, and every earlier check passed it because they all looked at the screen, never at the
sound. The silence there was not digital zeros - a slice of audio from outside the cue was used, so
no threshold on the segment alone can see it.

Every segment is built from a known narration file, so the gate compares the segment with its own
source instead of guessing what "normal" sound looks like:

  1. the file has an audio stream
  2. mean volume is above -40 dB
  3. no more than half the segment is silence at -40 dB
  4. the segment's mean is not far below the run's median (a -35 dB bed beside -20 dB narration)
  5. the segment matches its narration file: mean within 3 dB, and the waveform correlates with the
     source. A slice taken from another cue fails both.

usage:
  seg_audio.py <segdir>                 every video file, no source to compare with (rules 1-4)
  seg_audio.py <cfg.json>               the cfg build_par writes: segdir, cues[] with seg and audio
Every segment's mean volume is printed, not just pass or fail.
Exit 1 on any failing segment, naming it and the reason.
"""
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile

MEAN_FLOOR_DB = -40.0
SILENCE_DB = '-40dB'
MAX_SILENT_FRACTION = 0.5
RELATIVE_DROP_DB = 8.0
SOURCE_MATCH_DB = 3.0
MIN_CORR = 0.30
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


def pcm(path, tmp, name):
    """mono 8 kHz float samples, enough for a correlation and cheap to compute"""
    out = os.path.join(tmp, name + '.raw')
    sh('ffmpeg -v error -y -i "%s" -vn -ac 1 -ar 8000 -f f32le "%s"' % (path, out))
    return out


def correlate(a_raw, b_raw):
    """normalised cross-correlation of the raw waveforms, best over a small lag window.

    An envelope version of this was useless on a steady tone: a constant amplitude has no shape to
    compare. Raw samples at a few lags compare the sound itself, and a segment built from the wrong
    slice has no lag where it lines up.
    """
    try:
        import numpy as np
    except Exception:
        return None
    if not (os.path.exists(a_raw) and os.path.exists(b_raw)):
        return None
    a = np.fromfile(a_raw, dtype=np.float32)
    b = np.fromfile(b_raw, dtype=np.float32)
    n = min(a.size, b.size)
    if n < 8000:
        return None
    a = a[:n].astype(np.float64)
    b = b[:n].astype(np.float64)
    a -= a.mean()
    b -= b.mean()
    if not (np.linalg.norm(a) and np.linalg.norm(b)):
        return 0.0
    best = -1.0
    for lag in (0, 400, -400, 800, -800, 1600, -1600):
        if lag >= 0:
            x, y = a[lag:], b[:n - lag]
        else:
            x, y = a[:n + lag], b[-lag:]
        d = np.linalg.norm(x) * np.linalg.norm(y)
        if d:
            best = max(best, float(np.dot(x, y) / d))
    return best


def segments(arg):
    if arg.lower().endswith('.json'):
        cfg = json.load(open(arg, encoding='utf-8'))
        out = []
        for c in cfg.get('cues') or []:
            seg = c.get('seg')
            if seg:
                out.append((seg if os.path.isabs(seg) else os.path.join(cfg.get('segdir', ''), seg),
                            c.get('audio')))
        if not out and cfg.get('segdir'):
            return segments(cfg['segdir'])
        return out
    return [(os.path.join(arg, f), None) for f in sorted(os.listdir(arg))
            if f.lower().endswith(EXTS)]


def main():
    if len(sys.argv) < 2:
        print('usage: seg_audio.py <segdir|cfg.json>')
        return 2
    segs = segments(sys.argv[1])
    if not segs:
        print('SEG-AUDIO no segments found in %s' % sys.argv[1])
        return 1

    tmp = tempfile.mkdtemp(prefix='segaudio-')
    measured = []
    for s, audio in segs:
        if not os.path.exists(s):
            measured.append((s, audio, None, None, None, None, 'MISSING'))
            continue
        if not has_audio(s):
            measured.append((s, audio, None, None, None, None, 'NO-AUDIO-STREAM'))
            continue
        db = mean_db(s)
        if db is None:
            measured.append((s, audio, None, None, None, None, 'UNMEASURABLE'))
            continue
        fd, silent = silence_stats(s)
        measured.append((s, audio, db, fd, silent, None, None))

    known = [m[2] for m in measured if m[2] is not None]
    median = statistics.median(known) if known else None

    bad = []
    for s, audio, db, fd, silent, _x, err in measured:
        name = os.path.basename(s)
        if err:
            bad.append('%s %s' % (err, name))
            print('%-30s %-16s' % (name, err))
            continue
        frac = (silent / fd) if (fd and fd > 0) else 0.0
        line = '%-30s mean=%6.1f dB  silent=%3.0f%% of %.2fs' % (name, db, frac * 100, fd or 0)
        if db <= MEAN_FLOOR_DB:
            bad.append('SILENT %s (mean %.1f dB)' % (name, db))
        if frac > MAX_SILENT_FRACTION:
            bad.append('MOSTLY-SILENT %s (%.0f%% silence at %s)' % (name, frac * 100, SILENCE_DB))
        if median is not None and db <= median - RELATIVE_DROP_DB:
            bad.append('QUIETER-THAN-THE-RUN %s (mean %.1f dB, run median %.1f dB)'
                       % (name, db, median))
        if audio:
            if not os.path.exists(audio):
                bad.append('SOURCE-MISSING %s (%s)' % (name, audio))
            else:
                sdb = mean_db(audio)
                if sdb is not None:
                    line += '  source=%6.1f dB' % sdb
                    if abs(db - sdb) > SOURCE_MATCH_DB:
                        bad.append('SOURCE-LEVEL %s (segment %.1f dB, narration %.1f dB, '
                                   'over %.1f dB apart)' % (name, db, sdb, SOURCE_MATCH_DB))
                c = correlate(pcm(s, tmp, name + '_s'), pcm(audio, tmp, name + '_a'))
                if c is not None:
                    line += '  corr=%.2f' % c
                    if c < MIN_CORR:
                        bad.append('SOURCE-MISMATCH %s (correlation %.2f with its narration file)'
                                   % (name, c))
        print(line)

    print('SEG-AUDIO segments=%d median=%s bad=%d %s'
          % (len(segs), ('%.1f dB' % median) if median is not None else 'n/a', len(bad),
             'FAIL' if bad else 'pass'))
    for b in bad[:40]:
        print(b)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
