#!/usr/bin/env python3
"""dialogscan.py - refuse a film that shows a Windows dialog or the taskbar.

Main, 29 Dec: "any Windows dialog or taskbar in any frame = the film is rejected,
even when the content is fine." The sentinel scan only looked for harness text;
this looks for the desktop leaking into the frame.

usage: dialogscan.py <video> [--fps 2] [--start S] [--duration S] [--keep DIR]

Checks, on every sampled frame:
  1. Windows dialogs, by OCR of the full frame against a phrase blacklist.
  2. The taskbar: the bottom TASKBAR_PX rows of the frame must stay identical to
     the first sampled frame's strip. A taskbar appearing mid-film changes it.
Exit 1 on any hit, 0 when clean, so it can gate a build.
"""
import os
import re
import subprocess
import sys
import tempfile
import shutil

TASKBAR_PX = 40
PHRASES = [
    'select an app',
    'how do you want to open',
    'user account control',
    'windows security',
    'do you want to allow',
    'open with',
    'choose an app',
    'this app can',
]


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)


def main():
    if len(sys.argv) < 2:
        print('usage: dialogscan.py <video> [--fps N] [--start S] [--duration S]')
        return 2
    video = sys.argv[1]
    fps = 2
    start = None
    dur = None
    keep = None
    a = sys.argv[2:]
    i = 0
    while i < len(a):
        if a[i] == '--fps':
            fps = int(a[i + 1]); i += 2
        elif a[i] == '--start':
            start = a[i + 1]; i += 2
        elif a[i] == '--duration':
            dur = a[i + 1]; i += 2
        elif a[i] == '--keep':
            keep = a[i + 1]; i += 2
        else:
            i += 1
    d = keep or tempfile.mkdtemp(prefix='dialogscan-')
    os.makedirs(d, exist_ok=True)
    pre = []
    if start:
        pre.append('-ss ' + start)
    if dur:
        pre.append('-t ' + dur)
    # full frames, near-duplicates dropped, frame numbers kept as the filename
    cmd = ('ffmpeg -v error %s -i "%s" -vf "fps=%d" '
           '-vsync vfr -frame_pts 1 "%s/f_%%06d.png"') % (' '.join(pre), video, fps, d)
    r = sh(cmd)
    if r.returncode != 0:
        print('FFMPEG-FAIL', r.stderr[-400:])
        return 2
    frames = sorted(f for f in os.listdir(d) if f.startswith('f_') and f.endswith('.png'))
    if not frames:
        print('NO-FRAMES')
        return 2
    sh('cd "%s" && ls f_*.png | xargs -P 14 -I{} sh -c \'tesseract "{}" "{}.txt" '
       '--psm 6 >/dev/null 2>&1\'' % d)

    hits = []
    for f in frames:
        p = os.path.join(d, f + '.txt')
        if not os.path.exists(p):
            p = os.path.join(d, f + '.txt.txt')
        if not os.path.exists(p):
            continue
        txt = open(p, encoding='utf-8', errors='replace').read().lower()
        for ph in PHRASES:
            if ph in txt:
                hits.append((f, 'DIALOG', ph))
                break

    # taskbar: the bottom strip must not change from the first frame's strip
    base = os.path.join(d, 'strip0.raw')
    w = int(sh('ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "%s"'
               % video).stdout.strip().split('\n')[0] or 0)
    h = int(sh('ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "%s"'
               % video).stdout.strip().split('\n')[0] or 0)
    strip_hits = []
    if w and h:
        y = max(0, h - TASKBAR_PX)
        first = os.path.join(d, frames[0])
        sh('ffmpeg -v error -y -i "%s" -vf "crop=%d:%d:0:%d" -f rawvideo "%s"'
           % (first, w, TASKBAR_PX, y, base))
        b = open(base, 'rb').read() if os.path.exists(base) else b''
        for f in frames[1:]:
            tmp = os.path.join(d, 'strip.raw')
            sh('ffmpeg -v error -y -i "%s" -vf "crop=%d:%d:0:%d" -f rawvideo "%s"'
               % (os.path.join(d, f), w, TASKBAR_PX, y, tmp))
            cur = open(tmp, 'rb').read() if os.path.exists(tmp) else b''
            if b and cur and cur != b:
                strip_hits.append(f)
                if len(strip_hits) > 8:
                    break

    for f, kind, ph in hits[:20]:
        print('%s %s "%s"' % (kind, f, ph))
    if strip_hits:
        print('TASKBAR-CHANGED frames=' + ','.join(strip_hits[:8]))
    read = sum(1 for f in frames
               if os.path.exists(os.path.join(d, f + '.txt'))
               or os.path.exists(os.path.join(d, f + '.txt.txt')))
    incomplete = read < len(frames) * 0.9
    verdict = 'FAIL' if (hits or strip_hits) else ('INCOMPLETE' if incomplete else 'pass')
    print('DIALOGSCAN frames=%d ocr_read=%d dialog_hits=%d taskbar_hits=%d %s'
          % (len(frames), read, len(hits), len(strip_hits), verdict))
    if not keep:
        shutil.rmtree(d, ignore_errors=True)
    return 1 if (hits or strip_hits or incomplete) else 0


if __name__ == '__main__':
    sys.exit(main())
