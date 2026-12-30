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

INDENT-UNNORMALISED  a typeat whose payload starts with whitespace but whose beat does not normalise the
                cursor to column zero first (two `key:{HOME}` presses immediately before the typeat).
                Without that the payload's indent is added to whatever indent the editor already has:
                43 landed at column 0 with no indent in the payload, 48 landed at 30 spaces because the
                payload's indent was added to the line's own. The convention is one line: normalise to
                column zero, then the payload carries its complete indentation.

UNPROVEN-INDENT  a typeat with no leading whitespace into a .py or .yml target and no column-zero
                normalisation. It may be a legitimate top-level line, so this warns rather than fails -
                but it is not proven, and it is listed rather than passed.

YML-INDENT-NOT-CLEARED  a typeat with leading whitespace into a .yml/.yaml target that does not clear
                the indentation the new line inherited first. Measured on 30 Dec (probes 52721369317 and
                52721443640, identical on two pins): under autoIndent=none, Enter in a .sql opens an
                EMPTY line, and Enter in a .yml opens a line already carrying the previous line's
                indentation - 14 spaces inherited from a 14-space line. So the same payload lands in two
                different columns in the two file types, and a YAML payload that brings its own indent
                lands doubled. That is 48/2's marts.yml at 08:31. The .yml form clears first:
                {ENTER}, {END}, {ENTER}, +{HOME}, {DELETE}, {HOME}, {HOME}, then the payload.

SQL-DELETE-AT-ZERO  a typeat into a target that inherits nothing on Enter - .sql, .py, .sh, anything
                but .yml/.yaml - preceded by a {DELETE}. Python was measured on 30 Dec (probe
                52723338299): at four spaces and at eight, Enter opens an empty line, so Python takes the
                .sql form and a Delete there welds. Nothing was inherited there, so
                there is nothing to clear, and the Delete joins the next line onto this one - fct_trips
                welded exactly that way. The .sql form is {ENTER}, {END}, {ENTER}, {HOME}, {HOME}, payload.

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
    welded, nocursor, goto, onehome, unnorm, unproven = [], [], [], [], [], []
    ymlunclear, sqldelete = [], []
    undeclared = []
    # PRECHECK-UNDECLARED-FAIL (Main, 30 Dec): a page that shows a failure on purpose and whose
    # beat declares no allow_fail passes every other rule, films, and is then killed by
    # COMMAND-EXIT-NONZERO. On 43/1 run 52743091487 that cost five minutes of camera at beat six
    # of eighty-seven. The failure shapes are the course's own vocabulary, not the word "error":
    # 20 of 24 pages whose expected line is `PASS=1 WARN=0 ERROR=0` would trip a looser rule.
    FAIL_SHAPES = ('FAIL - ', 'WRONG ', 'STOPPED:', 'Traceback (most recent call last)')
    # THE PAGE'S `see` IS THE AUTHORITY (Main, 30 Dec). The beat's expectLines are not: on 43/1
    # the p09, p12, p20 and p27 beats carried page p06's failure text, so a rule reading
    # expectLines flagged five beats that show a passing summary. The page says what the learner
    # sees; the beat says what is typed. Compare the page.
    import os as _os
    pages = {}
    try:
        _root = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
        _pj = _os.path.join(_root, 'assets', 'l%s' % j.get('lecture'), 'pages.json')
        if _os.path.isfile(_pj):
            _pj_data = json.load(open(_pj, encoding='utf-8'))
            _list = _pj_data if isinstance(_pj_data, list) else _pj_data.get('pages', [])
            for _pg in _list:
                pages[str(_pg.get('id'))] = _pg.get('see')
    except Exception:
        pages = {}
    for b in j.get('beats', []):
        bid = b.get('id', '?')
        if b.get('allow_fail'):
            continue
        # a beat that runs nothing cannot fail: the failure text on a page belongs to the beat
        # that runs the command, not to the ones that talk about it
        if not (b.get('lines') or []):
            continue
        seen = pages.get(str(b.get('page')))
        if seen is None:
            seen = b.get('expectLines') or []
        if isinstance(seen, str):
            seen = [seen]
        for line in seen:
            if any(sh in str(line) for sh in FAIL_SHAPES):
                undeclared.append((bid, str(line)[:60]))
                break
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
        for ti, ts in enumerate(steps):
            if not ts.startswith('typeat:'):
                continue
            payload = ts[7:]
            first = payload[:1]
            # A column-zero landing is any of: two Homes (smart-home reaches column 0), or ^{HOME}
            # (top of the file), or the insertion form the film agent settled on - ^{END}, {ENTER},
            # +{HOME}, {DELETE}, {HOME}, {HOME} - which deletes the indentation the new line inherited
            # before the two Homes can mean column zero. ^{END} followed by {ENTER} is NOT a landing:
            # this harness runs with autoIndent=none, so Enter keeps the leading whitespace of the line
            # it splits and the cursor sits after it. That is how 43 lost a line at column 0 and how
            # 48/2 doubled one - the same missing step, seen from both sides.
            homes = 0
            k = ti - 1
            # a replace beat selects the line first: `{HOME}`, `{HOME}`, `+{END}`, then the payload.
            # The selection starts at column zero, so the Homes are counted before the +{END}.
            if k >= 0 and steps[k].strip() == 'key:+{END}':
                k -= 1
            while k >= 0 and steps[k].strip() == 'key:{HOME}':
                homes += 1
                k -= 1
            tail = [x.strip() for x in steps[max(0, ti - 8):ti]]
            at_zero = (homes >= 2) or ('key:^{HOME}' in tail)
            if first.isspace() and not at_zero:
                unnorm.append((bid, repr(payload[:40]), homes))
            if (not first.isspace()) and (not at_zero) and str(b.get('expect', '')).lower().endswith(('.py', '.yml', '.yaml')):
                unproven.append((bid, repr(payload[:40])))
            # LANDING-BY-FILE-TYPE (measured 30 Dec): Enter inherits the previous line's indentation in
            # .yml/.yaml and nothing at all in .sql, so each file type needs its own steps and each
            # form is wrong on the other file type.
            target = ''
            for st in steps[:ti]:
                if st.startswith('open:'):
                    target = st[5:].strip().lower()
            if not target:
                target = str(b.get('expect', '')).lower()
            cleared = ('key:+{HOME}' in tail and 'key:{DELETE}' in tail)
            if target.endswith(('.yml', '.yaml')):
                if first.isspace() and not cleared:
                    ymlunclear.append((bid, repr(payload[:40])))
            elif not target.endswith(('.yml', '.yaml')):
                # .sql, .py and .sh inherit nothing on Enter (measured: .py at four and eight spaces,
                # probe 52723338299), so a Delete there has nothing to clear and joins the next line.
                if 'key:{DELETE}' in tail:
                    sqldelete.append((bid, repr(payload[:40])))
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
    for bid, pay, homes in unnorm:
        print('INDENT-UNNORMALISED beat=%s payload=%s homes=%d' % (bid, pay, homes))
    for bid, pay in unproven:
        print('UNPROVEN-INDENT beat=%s payload=%s' % (bid, pay))
    for bid, pay in ymlunclear:
        print('YML-INDENT-NOT-CLEARED beat=%s payload=%s' % (bid, pay))
    for bid, line in undeclared:
        print('PRECHECK-UNDECLARED-FAIL beat=%s expects=%s (no allow_fail: COMMAND-EXIT will fail the take)' % (bid, line))
    for bid, pay in sqldelete:
        print('SQL-DELETE-AT-ZERO beat=%s payload=%s' % (bid, pay))
    for bid, seq in onehome:
        print('REPLACE-ONE-HOME beat=%s %s' % (bid, seq))
    for bid, seq in goto:
        print('GOTO-NO-JUMP beat=%s seq=%r' % (bid, seq))
    for bid, txt in nocursor:
        tag = 'INTENTIONAL' if bid in intentional else 'TYPEAT-NO-CURSOR'
        print('%-16s beat=%s typeat=%r' % (tag, bid, txt))
    # --intentional exempts every rule, not only the no-cursor one: a beat declared on the
    # branch is listed, not failed. On the L40 probe the declaration was counted
    # (intentional=1) and the beat still failed, which is a gate arguing with its own flag.
    bad = (len([1 for bid, _ in welded if bid not in intentional]) + len(undeclared) + len(goto) + len(onehome)
           + len(unnorm) + len(ymlunclear) + len([1 for bid, _ in sqldelete if bid not in intentional])
           + len([1 for bid, _ in nocursor if bid not in intentional]))
    print('BEATSET-TEXT %s welded=%d no_cursor=%d goto_no_jump=%d replace_one_home=%d indent_unnormalised=%d yml_indent_not_cleared=%d sql_delete_at_zero=%d unproven_indent=%d intentional=%d failed=%d' % (
        'PASS' if bad == 0 else 'FAIL', len(welded), len(nocursor), len(goto), len(onehome), len(unnorm), len(ymlunclear), len(sqldelete), len(unproven), len(intentional), bad), ' undeclared=%d' % len(undeclared))
    return 0 if bad == 0 else 1

if __name__ == '__main__':
    sys.exit(main())
