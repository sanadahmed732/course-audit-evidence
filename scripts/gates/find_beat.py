#!/usr/bin/env python3
"""find_beat.py - where in the film is this beat?

Matches a narration clip's loudness envelope against the film's own audio track and reports the
offset where that clip plays. Every sync question - "does the typing run past the voice here", "is
this segment in step with its narration" - starts with knowing where the beat is in the film, and
until this existed that was answered by guessing from the take's clock.

    find_beat.py --film FILM.mp4 --narr NARRDIR [--clips q01-c1,q17-c1] [--all] [--json]

Self-check, printed on every run: the first clip should land near 0 s and the last near the film's
end. If they do not, the offsets below them are not to be trusted - the method is reporting a
plausible place, not the right one.

Why the envelope and not the samples: the film's audio is re-encoded and mixed, so the waveform does
not match sample for sample. Loudness over 20 ms frames survives the encode and is what a beat's
position actually looks like.

Exit 0 when the self-check holds, 1 when it does not (a locator that cannot place the first and last
clip has not located anything), 2 when the film or the clips cannot be read.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

RATE = 8000
WIN = 160          # 20 ms at 8 kHz


def pcm(path, sr=RATE):
    fd, tmp = tempfile.mkstemp(suffix='.raw')
    os.close(fd)
    r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', str(sr),
                        '-f', 's16le', tmp], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit('CANNOT-READ %s: %s' % (path, (r.stderr or '')[-200:]))
    a = np.fromfile(tmp, dtype='<i2').astype(np.float32)
    os.unlink(tmp)
    return a


def env(x, win=WIN):
    n = len(x) // win
    if n == 0:
        return np.zeros(0, dtype=np.float32)
    return np.sqrt((x[:n * win].reshape(n, win) ** 2).mean(axis=1))


def locate(film_env, clip_env):
    q = clip_env - clip_env.mean()
    f = film_env - film_env.mean()
    nq = np.linalg.norm(q)
    if nq == 0 or len(f) < len(q):
        return -1.0, -1
    best_c, best_i = -2.0, -1
    for i in range(0, len(f) - len(q) + 1):
        w = f[i:i + len(q)]
        d = np.linalg.norm(w) * nq
        if d > 0:
            c = float(np.dot(w, q) / d)
            if c > best_c:
                best_c, best_i = c, i
    return best_c, best_i


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--film', required=True)
    ap.add_argument('--narr', required=True, help='directory of narration wavs named <page>-<cue>.wav')
    ap.add_argument('--clips', help='comma separated clip ids, e.g. q01-c1,q17-c1')
    ap.add_argument('--all', action='store_true', help='every wav in --narr')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    if not os.path.exists(a.film):
        print('CANNOT-READ %s' % a.film)
        return 2
    if a.clips:
        names = [c.strip() for c in a.clips.split(',') if c.strip()]
    elif a.all:
        names = sorted(f[:-4] for f in os.listdir(a.narr) if f.lower().endswith('.wav'))
    else:
        print('usage: find_beat.py --film FILM.mp4 --narr NARRDIR [--clips q01-c1,q17-c1] [--all] [--json]')
        return 2

    film = pcm(a.film)
    fe = env(film)
    print('FILM %s %.2f s frames=%d' % (a.film, len(film) / float(RATE), len(fe)))
    rows = []
    for name in names:
        p = os.path.join(a.narr, name + '.wav')
        if not os.path.exists(p):
            print('MISSING %s' % p)
            continue
        ce = env(pcm(p))
        c, i = locate(fe, ce)
        at = i * (WIN / float(RATE)) if i >= 0 else -1
        dur = len(ce) * (WIN / float(RATE))
        rows.append({'clip': name, 'at': round(at, 2), 'seconds': round(dur, 2), 'corr': round(c, 3),
                     'ends': round(at + dur, 2) if at >= 0 else -1})
        print('BEAT %-10s at %8.2f s  ends %8.2f s  clip %5.2f s  corr %.3f'
              % (name, at, at + dur, dur, c))

    # SELF-CHECK: the first clip of a film starts it, the last one ends it.
    ok = True
    if rows:
        first, last = rows[0], rows[-1]
        if first['at'] > 5.0:
            print('SELF-CHECK FAIL first clip %s sits at %.2f s, not at the start of the film'
                  % (first['clip'], first['at']))
            ok = False
        total = len(film) / float(RATE)
        if last['ends'] < total - 10.0:
            print('SELF-CHECK FAIL last clip %s ends at %.2f s of a %.2f s film'
                  % (last['clip'], last['ends'], total))
            ok = False
        if min(r['corr'] for r in rows) < 0.5:
            print('SELF-CHECK WARN a clip matched below corr 0.5 - that offset is a guess, not a find')
    if a.json:
        print(json.dumps(rows, indent=1))
    print('FIND-BEAT %s clips=%d' % ('OK' if ok else 'FAIL', len(rows)))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
