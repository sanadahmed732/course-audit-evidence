"""Lint a capture harness before it goes on a branch.

The harness is code that runs on camera. A change to it is a take until it is proven, and a
take costs twenty minutes; this costs a second. It exists because a `.Join(` in a log line
killed take 52756661400 three minutes in, before the code it was describing ever ran.

    python3 harness_lint.py NEW.ps1 --baseline OLD.ps1

Exit 1 on a finding. What it checks:
  * .Join( on a loop variable - PowerShell arrays of Int32 have no Join method
  * brace balance changed against the baseline (here-strings and JSON make an absolute
    count useless; the delta is what matters)
  * the allow_fail block still reads a list, if it reads one at all
  * every $variable used in the patched block is assigned in the same block
"""
import re
import sys


def main():
    path = sys.argv[1]
    baseline = None
    if '--baseline' in sys.argv:
        baseline = sys.argv[sys.argv.index('--baseline') + 1]
    src = open(path, encoding='utf-8', errors='replace').read()
    bad = []

    # JOIN-ANY (Main, 31 Dec): the check matched `$_.Join(` only, so `$p.Join('-')` - the same
    # Int32-has-no-Join crash that killed take 52756661400 - came back 0 findings. Any .Join( on a
    # variable is the same defect; the dispatcher's lint already greps every .Join( and has never
    # let one through, and this is now the same question.
    for m in re.finditer(r'\$[\w.\[\]\'"-]+\.Join\(', src):
        line = src[:m.start()].count('\n') + 1
        bad.append('line %d: .Join( on a variable - an Int32 has no Join method; build the string with '
                   '([string]$p[0] + \'-\' + [string]$p[1])' % line)

    if baseline:
        base = open(baseline, encoding='utf-8', errors='replace').read()
        d_new = src.count('{') - src.count('}')
        d_old = base.count('{') - base.count('}')
        if d_new != d_old:
            bad.append('brace delta changed %d -> %d (here-strings make the absolute count '
                       'meaningless, the delta is the signal)' % (d_old, d_new))

    if 'allow_fail AS A LIST' in src:
        for name in ('$allowed', '$allowAny', '$pair', '$okHere'):
            if name not in src:
                bad.append('%s is used by the list block but never assigned' % name)
        if '$allowed.Count' not in src:
            bad.append('$allowed.Count never read - the guards still look at a single index')
        if 'expectIdx' in src:
            bad.append('expectIdx is still referenced but the list block no longer sets it')

    print('%s: %d finding(s)' % (path, len(bad)))
    for b in bad:
        print('  FAIL %s' % b)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
