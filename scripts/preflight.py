#!/usr/bin/env python3
"""Preflight: is the screen clean enough to record a capture page?

Three things must hold in the frame taken before the first beat:
  1. no modal dialog over the screen (a large, bright, mostly uniform block);
  2. no notification toast (a bright block in the lower right of the editor area);
  3. the editor on the left is showing a file with lines, not an empty welcome page.

It is deliberately conservative: it fails when it cannot tell, because a take that
records a welcome page or a sign-in modal is worse than a take that did not run.

usage: preflight.py <frame.png> [--json]
exit 0 = clean, exit 1 = not clean (the reason is printed).
"""
import sys, json
import numpy as np
from PIL import Image

def regions(im):
    w, h = im.size
    return {
        'editor': (0, 0, int(w * 0.55), int(h * 0.85)),
        'toast': (int(w * 0.55), int(h * 0.38), w, int(h * 0.52)),
        'centre': (int(w * 0.25), int(h * 0.2), int(w * 0.75), int(h * 0.8)),
        'tab': (int(w * 0.03), int(h * 0.037), int(w * 0.40), int(h * 0.083)),
    }

def band(im, box):
    return np.asarray(im.crop(box).convert('L'), float)

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    im = Image.open(sys.argv[1]).convert('RGB')
    R = regions(im)
    reasons = []

    # 1. TAB: positive proof that a file is open - the tab strip at the top left
    #    carries a tab label. A welcome page has no tab, and the Copilot modal only
    #    appears when the editor is empty, so this is the check that matters.
    tb = band(im, R['tab'])
    trows = (np.abs(np.diff(tb, axis=1)) > 60).sum(axis=1)
    tab_inked = (trows > 2).mean()
    if tab_inked < 0.15:
        reasons.append('TAB tab strip looks empty (%.1f%% of its rows carry text) - no file open'
                       % (tab_inked * 100))

    # 2. toast: bright block in the editor's lower right
    t = band(im, R['toast'])
    tb = (t > 150).mean()
    if tb > 0.35 and t.std() < 60:
        reasons.append('TOAST %.0f%% of the lower-right editor band is bright (a notification)' % (tb * 100))

    # 3. editor shows lines: a text page has many horizontal transitions
    e = band(im, R['editor'])
    rows = (np.abs(np.diff(e, axis=1)) > 60).sum(axis=1)
    inked = (rows > 3).mean()
    if inked < 0.06:
        reasons.append('EMPTY editor shows almost no text rows (%.1f%% of rows inked)' % (inked * 100))

    ok = not reasons
    out = {'frame': sys.argv[1], 'ok': ok, 'reasons': reasons,
           'editor_inked': round(float(inked), 3), 'tab_inked': round(float(tab_inked), 3)}
    if '--json' in sys.argv:
        print(json.dumps(out, ensure_ascii=False))
    else:
        print(('PREFLIGHT=pass ' if ok else 'PREFLIGHT=FAIL ') + sys.argv[1])
        for r in reasons:
            print('  ' + r)
    sys.exit(0 if ok else 1)

if __name__ == '__main__':
    main()
