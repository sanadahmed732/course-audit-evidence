#!/usr/bin/env python3
"""takecheck.py - read the raw take for screen errors BEFORE building the film.

TAKE-HEALTH=pass says the harness finished, not that the screen is clean. This samples the take
(the take is already the terminal box in crop mode), OCRs every sample and reports the timestamps
that carry a shell or database error, so a bad take is caught in seconds instead of after a build.

usage: takecheck.py <take.mp4> [every_seconds] [--pattern REGEX]

Exit 0 = no error frame, 1 = at least one error frame, 2 = the take could not be read.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import concurrent.futures as cf

DEFAULT_PATTERN = (r'ERROR:|does not exist|syntax error|FATAL:|command not found|No such file|'
                   r'Permission denied|Traceback|STOPPED')


def main():
    if len(sys.argv) < 2:
        print('usage: takecheck.py <take.mp4> [every_seconds] [--pattern REGEX]')
        return 2
    take = sys.argv[1]
    every = 10.0
    pattern = DEFAULT_PATTERN
    a = sys.argv[2:]
    i = 0
    while i < len(a):
        if a[i] == '--pattern' and i + 1 < len(a):
            pattern = a[i + 1]; i += 2
        else:
            try:
                every = float(a[i])
            except ValueError:
                pass
            i += 1
    probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                            '-of', 'csv=p=0', take], capture_output=True, text=True)
    if probe.returncode != 0 or not probe.stdout.strip():
        print('FFPROBE-FAIL ' + probe.stderr.strip()[-200:])
        return 2
    dur = float(probe.stdout.strip())
    pat = re.compile(pattern)
    tmp = tempfile.mkdtemp(prefix='takecheck-')
    frames = []
    t = 0.0
    while t < dur:
        png = '%s/f_%05.1f.png' % (tmp, t)
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', '%.2f' % t,
                        '-i', take, '-frames:v', '1', png], check=True)
        frames.append((t, png))
        t += every

    def ocr(item):
        t, png = item
        txt = subprocess.run(['tesseract', png, '-', '--psm', '6'],
                             capture_output=True, text=True).stdout
        return t, [l.strip() for l in txt.splitlines() if pat.search(l)]

    hits = []
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        for t, lines in ex.map(ocr, frames):
            if lines:
                hits.append((t, lines))
    print('take=%s dur=%.1f samples=%d error_frames=%d'
          % (os.path.basename(take), dur, len(frames), len(hits)))
    for t, lines in hits[:20]:
        print('  %6.1fs  %s' % (t, ' | '.join(lines[:3])[:160]))
    shutil.rmtree(tmp, ignore_errors=True)
    return 1 if hits else 0


if __name__ == '__main__':
    sys.exit(main())
