#!/usr/bin/env python3
"""env_gate.py - refuse a beatset whose lecture needs packages and declares none.

A beatset's `env` block is the only thing that installs what the lecture imports.
A branch rebuilt from an older copy of the beatset loses that block silently, and
nothing fails until the film is four pages in:

    20:26:54 PAGE-EXPECT-MISMATCH beat=P05_C3 ... the film does not print
    Wrote data/orders.csv: 200000 orders, 8 columns
    /c/de-course/lecture-40 $ python make_orders.py
    ModuleNotFoundError: No module named 'pyarrow'

That is capture/l40, twice, on 30 Dec. `assets/l40/needs.txt` said `pyarrow`; the
beatset the run dispatched carried no `env` block to read it with.

usage: env_gate.py BEATSET.json [ASSETS_DIR]      ASSETS_DIR default: assets/
Exit 1 when the beatset's lecture has a non-empty needs.txt and the beatset has no
`env.needs` / `env.verify`, printed as `ENV-GAP <lecture> <what is missing>`.
Exit 0 otherwise, printed as `ENV-OK lecture=NN needs=... verify=...`.
"""
import json
import os
import sys


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip().splitlines()[-1])
        return 2
    path = argv[1]
    assets = argv[2] if len(argv) > 2 else 'assets'
    bs = json.load(open(path, encoding='utf-8'))
    lec = str(bs.get('lecture', '')).strip()
    if not lec:
        print('ENV-GAP no lecture field - cannot find its needs.txt')
        return 1
    key = 'l' + lec.lower().lstrip('l')
    needs_path = os.path.join(assets, key, 'needs.txt')
    declared = ''
    if os.path.exists(needs_path):
        declared = ' '.join(l.split('#')[0].strip() for l in open(needs_path, encoding='utf-8') if l.split('#')[0].strip())
    env = bs.get('env') or {}
    gaps = []
    if env.get('needs') and not os.path.exists(os.path.join(os.path.dirname(assets.rstrip('/')) or '.', env['needs'])):
        gaps.append('env.needs names %s, which is not in this tree' % env['needs'])
    if declared:
        if not env.get('needs'):
            gaps.append('assets/%s/needs.txt names %s but the beatset has no env.needs' % (key, declared))
        if not env.get('verify'):
            gaps.append('the beatset has no env.verify, so nothing proves the install landed')
        elif env.get('needs') and env['needs'] != 'assets/%s/needs.txt' % key:
            gaps.append('env.needs is %r, not assets/%s/needs.txt' % (env['needs'], key))
    for g in gaps:
        print('ENV-GAP %s %s' % (key, g))
    if gaps:
        return 1
    print('ENV-OK lecture=%s needs=%s verify=%s' % (key, env.get('needs') or '(none needed)', env.get('verify') or '-'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
