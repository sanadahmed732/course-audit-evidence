#!/usr/bin/env python3
"""Preflight: is the screen clean enough to record a capture page?

Standard library only, on purpose. The runner's pinned python has no numpy and no
Pillow, and a checker that cannot run must not report a pass: it reports
PREFLIGHT=UNKNOWN instead.

Three things must hold in the frame taken before the first beat:
  1. TAB   the tab strip carries a label, so a file is open (an empty editor shows
           the welcome page and then the Copilot sign-in panel);
  2. TOAST no bright block in the editor's lower right (a notification);
  3. EMPTY the editor shows text rows.

usage: preflight.py <frame.png> [--json]
exit 0 = clean, 1 = not clean, 2 = could not read the frame.
"""
import sys, json, zlib, struct


def load_png_gray(path):
    data = open(path, 'rb').read()
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a png')
    pos = 8
    idat = b''
    w = h = ct = bd = None
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if typ == b'IHDR':
            w, h, bd, ct, _comp, _filt, inter = struct.unpack('>IIBBBBB', chunk)
            if inter:
                raise ValueError('interlaced png')
        elif typ == b'IDAT':
            idat += chunk
        elif typ == b'IEND':
            break
    if bd != 8:
        raise ValueError('bit depth %s' % bd)
    ch = {0: 1, 2: 3, 4: 2, 6: 4}[ct]
    bpp = ch
    stride = w * bpp
    raw = zlib.decompress(idat)
    prev = bytearray(stride)
    rows = []
    i = 0
    for _y in range(h):
        f = raw[i]; i += 1
        line = bytearray(raw[i:i + stride]); i += stride
        if f == 1:
            for x in range(bpp, stride):
                line[x] = (line[x] + line[x - bpp]) & 255
        elif f == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif f == 3:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif f == 4:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                b = prev[x]
                c = prev[x - bpp] if x >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        prev = line
        if ch >= 3:
            rows.append([(299 * line[x * bpp] + 587 * line[x * bpp + 1] + 114 * line[x * bpp + 2]) // 1000
                         for x in range(w)])
        else:
            rows.append([line[x * bpp] for x in range(w)])
    return w, h, rows


def frac_rows_with_text(gray, box, threshold=60, min_transitions=3):
    x0, y0, x1, y1 = box
    hit = 0
    total = 0
    for y in range(y0, y1):
        row = gray[y]
        n = 0
        for x in range(x0 + 1, x1):
            if abs(row[x] - row[x - 1]) > threshold:
                n += 1
        total += 1
        if n > min_transitions:
            hit += 1
    return (hit / total) if total else 0.0

def count_rows_with_text(gray, box, min_transitions=3):
    """How many rows of the box carry text. Resolution independent: one row per line of code."""
    x0, y0, x1, y1 = box
    n = 0
    for y in range(y0, min(y1, len(gray))):
        row = gray[y]
        t = 0
        prev = row[x0] > 128
        for x in range(x0, min(x1, len(row))):
            cur = row[x] > 128
            if cur != prev:
                t += 1
            prev = cur
        if t >= min_transitions:
            n += 1
    return n



def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    path = sys.argv[1]
    try:
        w, h, gray = load_png_gray(path)
    except Exception as exc:
        print('PREFLIGHT=UNKNOWN cannot read the frame: %s' % exc)
        return 2

    tab = (int(w * 0.03), int(h * 0.037), int(w * 0.40), int(h * 0.083))
    toast = (int(w * 0.55), int(h * 0.38), w, int(h * 0.52))
    editor = (0, 0, int(w * 0.55), int(h * 0.85))

    reasons = []
    tab_inked = frac_rows_with_text(gray, tab, min_transitions=2)
    if tab_inked < 0.15:
        reasons.append('TAB tab strip looks empty (%.1f%% of its rows carry text) - no file open'
                       % (tab_inked * 100))

    x0, y0, x1, y1 = toast
    bright = 0
    total = 0
    vals = []
    for y in range(y0, y1):
        for x in range(x0, x1):
            v = gray[y][x]
            vals.append(v)
            total += 1
            if v > 150:
                bright += 1
    mean = sum(vals) / total if total else 0
    var = sum((v - mean) ** 2 for v in vals) / total if total else 0
    std = var ** 0.5
    tb = bright / total if total else 0
    if tb > 0.35 and std < 60:
        reasons.append('TOAST %.0f%% of the lower-right editor band is bright (a notification)' % (tb * 100))

    # Resolution independence: the count of rows that carry text does not change when the same
    # editor content is recorded in a bigger window, but the row count of the region does, so the
    # raw fraction fell from 6.3% (1680x640 take) to 4.7% (1920x1080 take) for the same screen and
    # refused a legitimate frame (run 51978056942). Normalise the denominator to the reference
    # editor height (640p), so the gate gives the same verdict at any take size. This changes no
    # threshold: 17 lines of code fail at 640p and at 1080p alike.
    # Count the rows that carry text and judge the count, not a fraction of the frame. A fraction
    # refused a legitimate 40-line file at 5.6% (run 51992949984) while an empty editor scores 0,
    # so the bar is eight real text rows: an empty or near-empty editor still fails, a page with
    # code on it does not.
    inked_rows = count_rows_with_text(gray, editor, min_transitions=3)
    ref_rows = max(1, int(round(640 * 0.85)))
    inked = inked_rows / ref_rows
    if inked_rows < 8:
        reasons.append('EMPTY editor shows almost no text rows (%d rows carry text, need 8)' % inked_rows)

    ok = not reasons
    out = {'frame': path, 'ok': ok, 'reasons': reasons,
           'editor_inked': round(inked, 3), 'tab_inked': round(tab_inked, 3)}
    if '--json' in sys.argv:
        print(json.dumps(out, ensure_ascii=False))
    else:
        print(('PREFLIGHT=pass ' if ok else 'PREFLIGHT=FAIL ') + path)
        for r in reasons:
            print('  ' + r)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
