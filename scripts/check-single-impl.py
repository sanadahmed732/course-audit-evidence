#!/usr/bin/env python3
"""Fail when an operation that must exist once exists twice.

Five failures on the night of 29-30 December came from the second copy of something and none from
the first: the command wait, the open-no-save rule, the typeat-unsaved rule, the save path, and the
process-tree detector itself. Each was fixed in the copy that ran and left the other one to be found
later. This check is the enforcement of that postmortem: one definition, and the expected number of
call sites, with line numbers when it does not hold.

Run:  python3 scripts/check-single-impl.py [path-to-capture-l1.ps1]
Exit: 0 when every expectation holds, 1 otherwise.
"""
import re, sys, os

DEFAULT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       'assets', 'harness', 'capture-l1.ps1')

# (name, regex, expected count). The count is part of the contract: a SINGLETON that becomes two is
# the failure this check exists for. KNOWN-PAIR entries are duplicates that are still in the file and
# are named as such - the check fails if one of them quietly disappears too, because a duplicate that
# vanishes without the merge is how a fix lands in the copy nobody runs.
OPS = [
    ('save dialog handler',              r"GUI=saveas-dialog path=",                 1),
    ('save verification',                r"GUI=savecheck path=",                     1),
    ('save promote',                     r"GUI=save-promote path=",                  1),
    ('save title check after save',      r"OPEN-OK file=.*after=save",               1),
    ('save blocked: dialog stuck',       r"throw \('SAVE-DIALOG-STUCK",              1),
    ('indent gate definition',           r"function Check-PageIndent",               1),
    ('indent check call sites',          r"Check-PageIndent ",                       3),
    ('open failure gate',                r"throw \('OPEN-FAIL",                      3),
    ('command wait, post-beat copy',     r"CMD-END-WAIT beat=",                      2),
    ('command wait, in-wait detector',   r"PROMPTWAIT=proc-tree",                    1),
    ('process-tree poll helper',         r"function Get-ProcBusy",                   1),
    ('process-tree baseline helper',     r"function Get-DescendantPids",             1),
    ('empty-frame gate',                 r"EMPTY-FRAMES total=",                     1),
    ('empty-frame refusal',              r"throw \('EMPTY-FRAMES-FAIL",              1),
    ('clip identity',                    r"CLIP-IDENTITY md5=",                      1),
    ('clip freshness guard',             r"throw \('CLIP-STALE",                     1),
    ('take verdict PASS',                r"Log \('TAKE-VERDICT=PASS",                1),
    ('take health stop',                 r"throw \('TAKE-HEALTH-FAIL",              1),
    ('failure frames',                   r"FAIL-FRAMES out=",                        1),
]

# the command wait still has two implementations on purpose-of-record: the in-wait detector and the
# post-beat copy. One of them must be folded into the other; until then the count is asserted so a
# third copy cannot appear unnoticed.
KNOWN_PAIR = {'command wait, post-beat copy'}

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    text = open(path, encoding='utf-8', errors='replace').read()
    lines = text.splitlines()
    bad = 0
    for name, pattern, want in OPS:
        hits = [i + 1 for i, l in enumerate(lines) if re.search(pattern, l)]
        ok = len(hits) == want
        if not ok:
            bad += 1
        mark = 'ok  ' if ok else ('PAIR' if name in KNOWN_PAIR and len(hits) == 2 else 'FAIL')
        shown = ','.join(str(h) for h in hits) if hits else 'none'
        print('%s %-32s want=%d got=%d lines=%s' % (mark, name, want, len(hits), shown))
    print('SINGLE-IMPL %s ops=%d failed=%d file=%s' % ('PASS' if bad == 0 else 'FAIL', len(OPS), bad, path))
    return 0 if bad == 0 else 1

if __name__ == '__main__':
    sys.exit(main())
