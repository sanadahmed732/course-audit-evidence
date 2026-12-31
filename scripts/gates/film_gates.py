#!/usr/bin/env python3
"""film_gates.py - the gates that judge a finished film, called by name, in one place.

These four were written and called by nothing. They cannot run at dispatch time or in the capture:
the capture produces a take, not a film, so the only place they can stop anything is the delivery
path, after the picture and the narration are muxed and before the film goes anywhere.

usage:
  python3 scripts/gates/film_gates.py --film FILM.mp4 [--fps 2]
          [--segdir DIR --cues CUES.json --audio NARRATION_DIR]
          [--log TAKE.log --beatset BS.json]

Runs, in this order, and stops at the first failure:
  DIALOGSCAN    scripts/gates/dialogscan.py   a Windows dialog or a taskbar in any frame
  MEASURE-FILM  scripts/gates/measure_film.py a measured field out of bounds
  SEG-AUDIO     scripts/gates/seg_audio.py    a segment that does not play its own narration
  SYNC-GATE     scripts/gates/sync_gate.py    a segment out of step with its narration, or a long silence

SEG-AUDIO and SYNC-GATE need the segments and the narration, which the builder has and a delivered
file does not; they are skipped by name when those inputs are absent, and a skip is printed as a skip
and never counted as a gate that passed.

Exit 0 only when every gate that ran came back clean: `FILM-GATES PASS gates=N`. Any failure prints
`FILM-GATE-FAIL <GATE>` with that gate's own output above it.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _arg(name, default=None):
    a = sys.argv
    if name in a:
        return a[a.index(name) + 1]
    return default


def run_gate(name, cmd):
    print('--- %s' % name)
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = ((r.stdout or '') + (r.stderr or '')).strip()
    if out:
        print(out[-2000:])
    if r.returncode != 0:
        print('FILM-GATE-FAIL %s rc=%d' % (name, r.returncode))
        return False
    return True


def main():
    film = _arg('--film')
    fps = _arg('--fps', '2')
    segdir = _arg('--segdir')
    cues = _arg('--cues')
    audio = _arg('--audio')
    log = _arg('--log')
    beatset = _arg('--beatset')
    if not film:
        print('usage: film_gates.py --film FILM.mp4 [--fps 2] [--segdir DIR --cues CUES.json '
              '--audio DIR] [--log TAKE.log --beatset BS.json]')
        return 2
    if not os.path.exists(film):
        print('FILM-GATE-FAIL FILM-MISSING %s - a gate that cannot open the film has not passed' % film)
        return 1

    ran = 0
    if not run_gate('DIALOGSCAN', [sys.executable, os.path.join(HERE, 'dialogscan.py'), film, '--fps', str(fps)]):
        return 1
    ran += 1

    mf = [sys.executable, os.path.join(HERE, 'measure_film.py'), film]
    if log:
        mf += ['--log', log]
    if beatset:
        mf += ['--beatset', beatset]
    if not run_gate('MEASURE-FILM', mf):
        return 1
    ran += 1

    if segdir and os.path.isdir(segdir):
        if not run_gate('SEG-AUDIO', [sys.executable, os.path.join(HERE, 'seg_audio.py'), segdir]):
            return 1
        ran += 1
        if cues and audio:
            cfg = os.path.join(segdir, '.film-gates-sync.json')
            import json
            with open(cfg, 'w', encoding='utf-8') as fh:
                json.dump({'cues': cues, 'segdir': segdir, 'audio': audio}, fh)
            if not run_gate('SYNC-GATE', [sys.executable, os.path.join(HERE, 'sync_gate.py'), cfg]):
                return 1
            ran += 1
        else:
            print('--- SYNC-GATE')
            print('SYNC-GATE SKIPPED - no --cues/--audio given; this gate did NOT run and is not counted')
    else:
        print('--- SEG-AUDIO / SYNC-GATE')
        print('SEG-AUDIO SYNC-GATE SKIPPED - no --segdir given; these gates did NOT run and are not counted')

    print('FILM-GATES PASS gates=%d' % ran)
    return 0


if __name__ == '__main__':
    sys.exit(main())
