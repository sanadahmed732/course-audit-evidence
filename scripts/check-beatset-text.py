#!/usr/bin/env python3
"""Precheck a beatset's typed text before a runner is spent on it.

Two rules, both derived from real failures:

WELDED-COMMENT  a '#' that directly follows a non-space character inside a typed payload. On 48/2 a
                beat typed a comment that welded onto the end of an existing line - `...period:
                hour}# The tables...` - and the YAML no longer parsed. Catchable from the text alone.

TYPEAT-NO-CURSOR  a beat whose gui types into the editor with no cursor-positioning step before the
                typeat. A bare {ENTER} does not count: it moves to the next line without saying which
                line. Only ^{HOME}, ^{END}, ^g, {HOME} or {END} count. Fifteen beats across the two
                43 beatsets and two in 48/2 welded their text onto a neighbouring line this way.

REPLACE-ONE-HOME  a line replace that selects to the end (`key:+{END}`) after only one `key:{HOME}`.
                One Home lands on the first non-blank column, so the selection starts after the old
                indentation and the new payload's indent is added to it - the line ends up over-indented
                and the file stops compiling. Two Homes select from column zero. Found by the film
                agent's replay on L12P15 before any run reached it.

GOTO-NO-JUMP    a ^g that is not followed by digits and then {ENTER}. ^g opens the Go to Line box and
                the digits type into the box; without the Enter to confirm, the jump never happens and
                the payload lands wherever the cursor was. Fifteen ^g beats had no Enter on 48/2, and
                the YAML error's column was the arithmetic of exactly that: 24 spaces of indent plus a
                38-character payload, welded at column 62.

Usage: check-beatset-text.py BEATSET.json [--intentional a,b,c]
Exit 1 if any unwelded rule is violated, 0 otherwise. Named-intentional beats are listed, not failed.
"""
import json, sys, re

CURSOR = re.compile(r'^(key:(\^\{?(HOME|END)\}?|\^g)|key:\{(HOME|END)\})', re.I)

def payloads(beat):
    out = []
    for step in beat.get('gui') or []:
        s = str(step)
        if s.startswith('typeat:'):
            out.append(('typeat', s[7:]))
        elif s.startswith('type:'):
            out.append(('type', s[5:]))
    return out

def main():
    if len(sys.argv) < 2:
        print('usage: check-beatset-text.py BEATSET.json [--intentional a,b,c]'); return 2
    path = sys.argv[1]
    intentional = set()
    if '--intentional' in sys.argv:
        intentional = set(sys.argv[sys.argv.index('--intentional') + 1].split(','))
    j = json.load(open(path, encoding='utf-8'))
    welded, nocursor, goto, onehome = [], [], [], []
    for b in j.get('beats', []):
        bid = b.get('id', '?')
        for kind, txt in payloads(b):
            for line in str(txt).split('\n'):
                # a welded YAML comment reads `hour}# The tables`, so require a space after the
                # hash; that also keeps f-string text such as f"{key}#{n}" out of the rule.
                m = re.search(r'\S#\s', line)
                if m and not line.lstrip().startswith('#'):
                    welded.append((bid, kind, line.strip()[:90]))
        steps = [str(s) for s in (b.get('gui') or [])]
        for gi, gs in enumerate(steps):
            if gs.strip().lower() != 'key:^g':
                continue
            nxt = steps[gi + 1] if gi + 1 < len(steps) else ''
            after = steps[gi + 2] if gi + 2 < len(steps) else ''
            if not (re.match(r'^key:\d+$', nxt.strip()) and after.strip() == 'key:{ENTER}'):
                goto.append((bid, ' '.join(x.strip() for x in steps[gi:gi + 3])))
        for hi, hs in enumerate(steps):
            if hs.strip() != 'key:+{END}':
                continue
            homes = 0
            k = hi - 1
            while k >= 0 and steps[k].strip() == 'key:{HOME}':
                homes += 1
                k -= 1
            if homes < 2:
                onehome.append((bid, 'homes=%d before +{END}' % homes))
        for i, s in enumerate(steps):
            if not s.startswith('typeat:'):
                continue
            before = steps[:i]
            if not any(CURSOR.match(x) for x in before):
                nocursor.append((bid, s[7:][:70]))
            break
    print('== %s lecture=%s beats=%d' % (path, j.get('lecture'), len(j.get('beats', []))))
    for bid, kind, line in welded:
        print('WELDED-COMMENT beat=%s %s %r' % (bid, kind, line))
    for bid, seq in onehome:
        print('REPLACE-ONE-HOME beat=%s %s' % (bid, seq))
    for bid, seq in goto:
        print('GOTO-NO-JUMP beat=%s seq=%r' % (bid, seq))
    for bid, txt in nocursor:
        tag = 'INTENTIONAL' if bid in intentional else 'TYPEAT-NO-CURSOR'
        print('%-16s beat=%s typeat=%r' % (tag, bid, txt))
    bad = len(welded) + len(goto) + len(onehome) + len([1 for bid, _ in nocursor if bid not in intentional])
    print('BEATSET-TEXT %s welded=%d no_cursor=%d goto_no_jump=%d replace_one_home=%d intentional=%d failed=%d' % (
        'PASS' if bad == 0 else 'FAIL', len(welded), len(nocursor), len(goto), len(onehome), len(intentional), bad))
    return 0 if bad == 0 else 1

if __name__ == '__main__':
    sys.exit(main())
