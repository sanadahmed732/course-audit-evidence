#!/usr/bin/env python3
"""band_gate.py - did this take run with the prompt-band fix?

Main, 31 Dec: a beat's real span is typing + the harness's wait for the command to finish + pad, and
the wait is the term the beatset cannot plan. In the l41p2 take every command waited out a ~12 s
timeout (`signal=band-moving band-stable=1`) because the prompt band was never recognised; with this
morning's fix the same wait is ~3 s (`signal=band-prompt band-stable=3`).

That difference decides whether Ahmed's rule can be met at all: the L16 beatsets are predicted at
24-28 % narration coverage at +12 s per command and 56-61 % at +3 s. A take that ran without the fix
must not reach a build, because the film that comes out of it will look like a script failure and
will be paid for with 169 clips of narration.

    band_gate.py --log TAKE.log [--max-wait 5.0] [--json]

Pass: every CMD-END-WAIT shows band-stable >= 3, or completed in at most --max-wait seconds.
Fail: any command that waited longer than --max-wait with band-stable < 3 - printed per beat, with
the numbers, so the take is named rather than the pipeline.
Exit 0 pass, 1 fail, 2 when the log has no CMD-END-WAIT lines at all (a take with no commands cannot
be judged on this, and that is not a pass).
"""
import argparse
import json
import re
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--log', required=True)
    ap.add_argument('--max-wait', type=float, default=5.0)
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    rows = []
    for line in open(a.log, encoding='utf-8', errors='replace'):
        m = re.search(r'CMD-END-WAIT beat=(\S+) waited=([0-9.]+)\s+signal=(\S+).*?band-stable=(\d+)', line)
        if not m:
            m2 = re.search(r'CMD-END-WAIT beat=(\S+) waited=([0-9.]+)\s+signal=(\S+)', line)
            if m2:
                rows.append({'beat': m2.group(1), 'waited': float(m2.group(2)),
                             'signal': m2.group(3), 'stable': None})
            continue
        rows.append({'beat': m.group(1), 'waited': float(m.group(2)),
                     'signal': m.group(3), 'stable': int(m.group(4))})

    if not rows:
        print('BAND-GATE NO-COMMANDS %s has no CMD-END-WAIT lines - a take with nothing to wait for '
              'cannot be judged on the band fix, and this is not a pass' % a.log)
        return 2

    bad = [r for r in rows if r['waited'] > a.max_wait and (r['stable'] is None or r['stable'] < 3)]
    good = [r for r in rows if r not in bad]
    waits = sorted(r['waited'] for r in rows)
    med = waits[len(waits) // 2]
    print('BAND-GATE %d commands, median wait %.2f s, %d recognised the prompt band (band-stable>=3), '
          '%d waited out a timeout' % (len(rows), med, len(good), len(bad)))
    for r in bad:
        print('BAND-GATE FAIL %s waited=%.2fs signal=%s band-stable=%s - this take ran without the '
              'prompt-band fix' % (r['beat'], r['waited'], r['signal'],
                                   'none' if r['stable'] is None else r['stable']))
    if a.json:
        print(json.dumps(rows, indent=1))
    if bad:
        print('BAND-GATE REFUSED - %d of %d commands paid the timeout. A build from this take would '
              'carry that silence into the film and look like a script failure.' % (len(bad), len(rows)))
        return 1
    print('BAND-GATE OK every command completed on the prompt band')
    return 0


if __name__ == '__main__':
    sys.exit(main())
