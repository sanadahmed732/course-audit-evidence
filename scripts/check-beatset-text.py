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

FAILS-BY-DESIGN  a beat that declares allow_fail must also declare fails_by_design - the phrases the
                page is meant to show - and a beat that declares fails_by_design must declare allow_fail.
                One without the other is a declaration nobody can check: the exit code says a failure is
                expected and the phrases say which one, and a reader needs both to tell a page that
                teaches an error from a page that has one. The phrases must be a FAILURE SHAPE - WRONG,
                FAIL, STOPPED:, or ERROR= with a non-zero count - because PASS=1 WARN=0 ERROR=0 is a page
                proving there are no errors, and matching the bare word ERROR would fail two thirds of
                the course.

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

LIMIT, AND IT IS THE IMPORTANT LINE: this checker reads KEYSTROKES. The replay runs them against a
buffer and parses the file that comes out. On 30 Dec L49P2 and L50P1 passed every rule here and still
produced a job.py with a syntax error at line 9 and a compose.yaml that will not parse. So a file is
ready only when BOTH the checker and the replay pass, and when they disagree the REPLAY WINS. This
tool is a fast pre-filter that runs before a take is spent; it cannot see what a buffer does.

Usage: check-beatset-text.py BEATSET.json [--intentional a,b,c]
Exit 1 if any unwelded rule is violated, 0 otherwise. Named-intentional beats are listed, not failed.
"""
import json, sys, re
# STDOUT-UTF8 (Main, 2 Jan, run 53270828294): the cue text in these messages is Arabic, and on the
# runner's non-UTF-8 console the print of the first CUE-PROMISES-NO-ASSERTION line killed the process
# before it reached the summary. The loader then recorded "BEATSET-PRECHECK-FAIL" and nothing else -
# a refusal with no names in it. The gate lines are the point of the checker; they must survive.
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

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

FAILSHAPE_OLD = re.compile(r'\bWRONG\b|\bFAIL\b|STOPPED:|ERROR=[1-9]')
# FAILSHAPE (30 Dec, widened on Main's decision): the four tokens below were blind to the
# failure conventions these films actually use - a checker that prints "0 of 6 passed" and
# exits 1, a python script that raises FileNotFoundError. A rule that refuses a phrase the
# command really prints is not strict, it is blind. The rule still refuses a phrase that a
# PASSING run would also print ("Runs : 8", "Verified : 3 of 3", a cost table) - those are
# the negative fixtures in assets/harness/fails-by-design-phrases.json and they must stay
# refused forever. Run `check-beatset-text.py --self-test` after any change to this rule.
FAILSHAPE = re.compile(
    r'\bWRONG\b|\bFAIL(?:ED|URE|S)?\b|STOPPED:|ERROR\s*=\s*[1-9]'
    r'|Traceback \(most recent call last\)'
    r'|\b[A-Za-z_][\w.]*(?:Error|Exception|NoSuchObject)\b'
    r'|\bNo such (?:file|table|bucket|object|key|directory)\b|\bNo delete marker\b'
    r'|\bnot found\b|\bnot built yet\b'
    r'|\bNothing (?:is published|to build|to do)\b'
    r'|\brefused\b|\bdenied\b|\binvalid\b|\bmissing\b|\bcannot\b|\bcan\'t\b'
    r'|\bunknown\b|\bnone\b|\b0 object', re.I)
def is_failure_shape(phrase):
    t = str(phrase).strip()
    # FATAL (31 Dec, Main's decision): git is not our program and does not print WRONG or FAILED, so
    # a real exit-128 failure - "fatal: not a git repository (or any of the parent directories): .git"
    # - was refused as "not a failure shape", which calls a failing command a pass. Anchored at the
    # start, in git's own dialect, and nothing else about the rule touched. The negative fixtures
    # (Runs : 8 / Verified : 3 of 3 / Kept : 7 / 3 passed in 1.20s / READY) must still be refused;
    # `--self-test` proves it.
    if re.match(r'fatal:', t, re.I):
        return True
    if FAILSHAPE.search(t):
        return True
    # "N of M passed" is a failure only when N is below M - "6 of 6 passed" proves nothing.
    m = re.search(r'(\d+)\s+of\s+(\d+)\s+passed', t, re.I)
    if m and int(m.group(1)) < int(m.group(2)):
        return True
    return False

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
    fbdesign = []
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
            # REPLACE-SELECTION (30 Dec): `+{END}` then `{DELETE}` deletes the SELECTION - the old line
            # from column zero to its end - and the payload then lands at column zero. Counting the
            # Delete as a cursor step made every replace beat read as homes=0, which is how four
            # L49P2 beats and two L50P2 beats were refused for doing the right thing.
            if (k >= 1 and steps[k].strip() == 'key:{DELETE}'
                    and steps[k-1].strip() in ('key:+{END}', 'key:+{HOME}')):
                k -= 2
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
            # two legitimate ways to clear an inherited indent: select it (+{HOME}) and delete it,
            # or replace the whole line from column zero (+{END} then DELETE, the REPLACE form).
            cleared = ('key:{DELETE}' in tail and ('key:+{HOME}' in tail or 'key:+{END}' in tail))
            if target.endswith(('.yml', '.yaml')):
                if first.isspace() and not cleared:
                    ymlunclear.append((bid, repr(payload[:40])))
            elif not target.endswith(('.yml', '.yaml')):
                # .sql, .py and .sh inherit nothing on Enter (measured: .py at four and eight spaces,
                # probe 52723338299), so a Delete there has nothing to clear and joins the next line.
                sel = any(tail[i] == 'key:{DELETE}' and i > 0 and tail[i-1] == 'key:+{END}'
                          for i in range(len(tail)))
                bare = ('key:{DELETE}' in tail) and not sel
                if bare:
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
    # FAILS-BY-DESIGN: the pair, both ways, plus the shape of each phrase.

    envassert = []
    shapeshape = []
    for b in j.get('beats', []):
        bid = b.get('id', '?')
        af = b.get('allow_fail')
        fbd = b.get('fails_by_design')
        if af is not None and not fbd:
            fbdesign.append((bid, 'allow_fail declared with no fails_by_design - the code says a failure is expected, nothing says which'))
            continue
        if fbd and af is None:
            fbdesign.append((bid, 'fails_by_design declared with no allow_fail - the page expects a failure but the take would fail on it'))
            continue
        if fbd:
            if isinstance(fbd, str): fbd = [fbd]
            # PARTIAL-COUNT (Main, 30 Dec): a partial count is the same evidence class as a partial
            # pass - "Created : 0 of 3" is "1 of 6 passed" with a different noun. But it is only
            # evidence when the page predicted it: the phrase must be in this beat's own expectLines
            # and the beat must declare a non-zero exit. Without both, the clause would be a rubber
            # stamp for any number scraped from anywhere, so it does not apply.
            exp = [str(x) for x in (b.get('expectLines') or [])]
            for ph in fbd:
                if is_failure_shape(ph):
                    continue
                m = re.search(r'\b(\d+)\s+of\s+(\d+)\b', str(ph))
                partial = bool(m and int(m.group(1)) < int(m.group(2)))
                predicted = any(str(ph) in e or e in str(ph) for e in exp)
                codes = []
                if isinstance(af, dict):
                    codes = [af.get('code')]
                elif isinstance(af, list):
                    codes = [x.get('code') for x in af if isinstance(x, dict)]
                nonzero = any(c not in (0, None, '0') for c in codes)
                if partial and predicted and nonzero:
                    continue
                why = 'not a failure shape'
                if partial and not predicted:
                    why = 'a partial count that this beat does not expect - the page never predicted it'
                elif partial and not nonzero:
                    why = 'a partial count with no non-zero exit declared'
                fbdesign.append((bid, 'fails_by_design phrase is %s: %r - PASS=1 WARN=0 ERROR=0 is a page proving there are no errors' % (why, str(ph)[:60])))
    # ENV-ERROR-ASSERTED (Main, 30 Dec): a declaration may assert a DESIGNED failure and may never
    # assert a missing input. "FAIL - columns", "WRONG type", "0 of 6 passed" are designed; a
    # FileNotFoundError, "cannot open", "cannot access", a Traceback or an Errno is the environment
    # failing to do its job. L40 P05_C3 asserted `head: cannot open ... No such file or directory`
    # on a page where an earlier beat had just created that file - the scan had recorded a broken
    # environment's error as the page's text, and a take that matched it would be a broken take
    # signed off as green. A beat may still declare one of these if it declares allow_fail, because
    # then it is saying "this command is meant to fail"; without that, it is asserting the film is
    # broken.
    ENVFAIL = re.compile(r'FileNotFoundError|No such file|cannot open|cannot access|Traceback \(most recent call last\)|\bErrno \d|WinError', re.I)
    for b in j.get('beats', []):
        if b.get('allow_fail'):
            continue
        texts = list(b.get('expectLines') or [])
        if isinstance(b.get('fails_by_design'), (list, tuple)):
            texts += list(b['fails_by_design'])
        elif b.get('fails_by_design'):
            texts.append(b['fails_by_design'])
        for t in texts:
            if ENVFAIL.search(str(t)):
                envassert.append((b.get('id', '?'), str(t)[:70]))
                break
    # PLATFORM-SHAPE (Main, 30 Dec, from the design logs): the design runs were Git Bash on Windows
    # inside Linux containers, so their OUTPUT is the same shape the film has. What is NOT stable is
    # (a) the header - "TESTED on Linux", "GNU bash ...", "=== CONTINUOUS RUN ... Linux ..." - which
    # describes the container and never appears in a film; (b) pip download lines, which change with
    # any pip release; and (c) any line carrying an absolute path, because MSYS path conversion turns
    # /hello.py into //hello.py on the way through Git Bash. A declaration built from one of those
    # can never match the film, and "changes with the platform" and "changes with the tool version"
    # are different failures: narrowing fixes the first, only a different line fixes the second.
    SHAPE = [
        (re.compile(r'^\s*(?:TESTED on Linux|GNU bash|=== CONTINUOUS RUN)', re.I), 'container header, never on screen'),
        (re.compile(r'^\s*(?:Collecting|Downloading|Using cached|Successfully installed)\b'), 'pip output, changes with the tool version'),
        (re.compile(r'(?<![A-Za-z0-9])//[A-Za-z0-9_.-]+'), 'a doubled slash is MSYS path conversion, not what the film prints'),
    ]
    for b in j.get('beats', []):
        texts = list(b.get('expectLines') or [])
        if isinstance(b.get('fails_by_design'), (list, tuple)):
            texts += list(b['fails_by_design'])
        elif b.get('fails_by_design'):
            texts.append(b['fails_by_design'])
        for t in texts:
            for rx, why in SHAPE:
                if rx.search(str(t)):
                    shapeshape.append((b.get('id', '?'), str(t)[:60], why))
                    break
    # SETUP-ABSOLUTE (Main, 30 Dec): a setup line is the only part of a beatset that runs OUTSIDE the
    # filmed terminal - it runs in the repo directory, in the harness's own shell - and nothing in the
    # file marks it as different. So a relative path that is right in `lines` is wrong in `setup`, and
    # three takes were lost to exactly that (python /tmp/prep_p24c1.py, a POSIX path Windows Python
    # reads as C:\tmp\...). Refuse at dispatch, and say what to write instead.
    setupbad = []
    ABS = re.compile(r'^(?:/|[A-Za-z]:/|\$|%|~|")')
    for b in j.get('beats', []):
        bid = b.get('id', '?')
        for line in (b.get('setup') or []):
            line = str(line)
            if not line.strip() or line.strip().startswith('#'):
                continue
            targets = re.findall(r'>>?\s*([^\s&|;]+)', line)
            scripts = re.findall(r'\bpython3?\s+([^\s&|;]+)', line)
            for t in targets + scripts:
                t = t.strip('"\'')
                if t in ('/dev/null', '&1', '&2') or t.startswith('-'):
                    continue
                if not ABS.match(t):
                    setupbad.append((bid, t, 'setup runs in the repo directory, not the film folder'))
    for bid, t, why in setupbad:
        print('SETUP-RELATIVE beat=%s path=%r - %s; make it absolute (C:/de-course/<lecture>/%s)' % (bid, t, why, t.split('/')[-1]))
    print('== %s lecture=%s beats=%d' % (path, j.get('lecture'), len(j.get('beats', []))))
    for bid, kind, line in welded:
        print('WELDED-COMMENT beat=%s %s %r' % (bid, kind, line))
    for bid, pay, homes in unnorm:
        print('INDENT-UNNORMALISED beat=%s payload=%s homes=%d' % (bid, pay, homes))
    for bid, pay in unproven:
        print('UNPROVEN-INDENT beat=%s payload=%s' % (bid, pay))
    for bid, why in fbdesign:
        print('FAILS-BY-DESIGN beat=%s %s' % (bid, why))
    for bid, txt, why in shapeshape:
        print('PLATFORM-SHAPE beat=%s %r - %s' % (bid, txt, why))
    for bid, txt in envassert:
        print('ENV-ERROR-ASSERTED beat=%s %r - an environment failure asserted as page text, with no allow_fail' % (bid, txt))
    for bid, pay in ymlunclear:
        print('YML-INDENT-NOT-CLEARED beat=%s payload=%s' % (bid, pay))
    for bid, pay in sqldelete:
        print('SQL-DELETE-AT-ZERO beat=%s payload=%s' % (bid, pay))
    for bid, seq in onehome:
        print('REPLACE-ONE-HOME beat=%s %s' % (bid, seq))
    for bid, seq in goto:
        print('GOTO-NO-JUMP beat=%s seq=%r' % (bid, seq))
    for bid, txt in nocursor:
        tag = 'INTENTIONAL' if bid in intentional else 'TYPEAT-NO-CURSOR'
        print('%-16s beat=%s typeat=%r' % (tag, bid, txt))
    # EXPECT-ON-EMPTY-BEAT (Main, 30 Dec): the harness only checks expectations on a beat that runs a
    # command, so an expectation on a beat with no command can never fail. Those were 25 to 34 per
    # beatset - decorative coverage that reads exactly like a real mismatch. It is a failure here.
    empty = [(b.get('id', '?'), len(b.get('expectLines') or []))
             for b in j.get('beats', []) if not b.get('lines') and b.get('expectLines')]
    for bid, n in empty:
        print('EXPECT-ON-EMPTY-BEAT beat=%s expectations=%d - this beat runs no command, so these can never fail' % (bid, n))
    withboth = len([1 for b in j.get('beats', []) if b.get('lines') and b.get('expectLines')])
    nocmd = len([1 for b in j.get('beats', []) if not b.get('lines')])
    gap = len([1 for b in j.get('beats', []) if b.get('lines') and not b.get('expectLines')])
    pages = {}
    for b in j.get('beats', []):
        pages.setdefault(b.get('page'), []).append(bool(b.get('lines')))
    dead = sorted(pg for pg, v in pages.items() if not any(v))
    print('BEATSET-COVERAGE beats_with_command_and_expectation=%d no_command=%d command_without_expectation=%d pages=%d pages_without_any_command=%d dead_pages=%s' % (
        withboth, nocmd, gap, len(pages), len(dead), ','.join(dead[:40]) if dead else 'none'))
    # CUE-PROMISES-COUNT (Main, 31 Dec): a cue that promises a count or a shape - "two lines",
    # "three rows", "each one with the time" - is a promise the page makes to the learner, and 13_04
    # made it with no assertion at all: on an empty log the beat would have passed and the film would
    # have shown a lie. A promise is covered when this beat, or the beat that produced the screen
    # just before it, carries an assertion or declares typedOnly with a reason. Otherwise it fails.
    # The promise is about the SHAPE OF THE SCREEN: a cue that talks about lines, rows or regions is
    # promising the learner a shape, and that shape must be asserted. A first attempt also matched bare
    # numerals and number words and fired on "a folder for the lecture: sixteen" and "these two steps" -
    # three hits, three false positives, which is worse than no rule. Only the unit nouns count now.
    # Arabic has no \b that Python can use here: the first version matched "صف" inside "ووصف" and fired
    # on a cue about the project description. The boundary is explicit now - the word must stand alone.
    _B = r'(?:^|[\s،.:؛!؟\-])'
    _E = r'(?=$|[\s،.:؛!؟\-])'
    NUMWORD = re.compile(_B + r'(سطرين|سطر|سطور|صفين|صف|صفوف|سطرين)' + _E + r'|' + _B + r'(lines?|rows?|regions?)' + _E, re.I)
    def _asserts(bb):
        # typedOnly does NOT cover a promise: 13_04's cue promised two lines and its typedOnly string was
        # stale text from a broken tree, which is exactly how a promise went unasserted. A promise needs
        # a real expectation on this beat or on the one that produced the screen.
        return bool(bb.get('expectLines') or bb.get('expect') or bb.get('afterSha'))
    promise = []
    bl = list(j.get('beats', []))
    for i, bb in enumerate(bl):
        cue = str(bb.get('cueText') or bb.get('cue') or '')
        if not cue or not NUMWORD.search(cue):
            continue
        if _asserts(bb):
            continue
        prev = bl[i - 1] if i > 0 else {}
        if _asserts(prev):
            continue
        promise.append((bb.get('id', '?'), cue[:70]))
    for bid, cue in promise:
        print('CUE-PROMISES-NO-ASSERTION beat=%s cue=%r - the cue promises a count or a shape and neither this beat nor the one before it asserts anything' % (bid, cue))
    # STALE-TYPEDONLY (Main, 31 Dec): the harness checks expectLines before typedOnly, so a beat that
    # carries both asserts and its typedOnly string is dead text - and it inflates the typedOnly count
    # a report is read against. Printed, never fatal: the coverage is real, the declaration is not.
    stale = [(b.get('id', '?'), str(b.get('typedOnly'))[:60]) for b in bl
             if b.get('typedOnly') and (b.get('expectLines') or b.get('expect'))]
    for bid, why in stale:
        print('STALE-TYPEDONLY beat=%s %r - this beat asserts its output, so the typedOnly declaration is inert and the typedOnly count is one too high' % (bid, why))
    bad = len(setupbad) + len(welded) + len(goto) + len(onehome) + len(unnorm) + len(ymlunclear) + len(sqldelete) + len(fbdesign) + len(envassert) + len(shapeshape) + len(empty) + len(promise) + len([1 for bid, _ in nocursor if bid not in intentional])
    print('BEATSET-TEXT %s welded=%d no_cursor=%d goto_no_jump=%d replace_one_home=%d indent_unnormalised=%d yml_indent_not_cleared=%d sql_delete_at_zero=%d fails_by_design=%d unproven_indent=%d intentional=%d cue_promises=%d stale_typedonly=%d failed=%d' % (
        'PASS' if bad == 0 else 'FAIL', len(welded), len(nocursor), len(goto), len(onehome), len(unnorm), len(ymlunclear), len(sqldelete), len(fbdesign), len(unproven), len(intentional), len(promise), len(stale), bad))
    return 0 if bad == 0 else 1

def self_test():
    """Run the FAILS-BY-DESIGN shape rule against the fixture file.

    The rule is a heuristic, and a heuristic that is only checked by eye drifts. Every phrase the
    rule accepts and every phrase it must still refuse lives in assets/harness/fails-by-design-phrases.json.
    A refusal that starts passing, or an acceptance that starts failing, is a bug in the rule and
    exits non-zero here before it can reach a beatset.
    """
    import json, os
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, '..', 'assets', 'harness', 'fails-by-design-phrases.json')
    if not os.path.exists(path):
        print('SELF-TEST-FAIL fixture file not found: %s' % os.path.normpath(path))
        return 1
    j = json.load(open(path, encoding='utf-8'))
    bad = 0
    # TEXT-RULE FIXTURES (30 Dec): the three class rules had no fixtures at all, so the only way to
    # check a change was to hand-read seven beatsets - which is what broke L49P2 and L50P2. Each case
    # is a miniature beatset run through this same file; expect = must fire, must_not = must stay silent.
    tfx = os.path.join(here, '..', 'assets', 'harness', 'text-rule-fixtures.json')
    if os.path.exists(tfx):
        import subprocess, tempfile
        cases = json.load(open(tfx, encoding='utf-8')).get('cases', [])
        for c in cases:
            fd, tmp = tempfile.mkstemp(suffix='.json'); os.close(fd)
            open(tmp, 'w', encoding='utf-8').write(json.dumps(c['beatset']))
            out = subprocess.run([sys.executable, os.path.abspath(__file__), tmp],
                                 capture_output=True, text=True).stdout
            os.unlink(tmp)
            fired = set(re.findall(r'(?m)^([A-Z][A-Z0-9-]+) beat=', out))
            for r in c.get('expect', []):
                if r not in fired:
                    print('SELF-TEST-FAIL %r: %s did not fire' % (c['name'], r)); bad += 1
            for r in c.get('must_not', []):
                if r in fired:
                    print('SELF-TEST-FAIL %r: %s fired when it must not' % (c['name'], r)); bad += 1
        print('TEXT-RULE-CASES cases=%d failed=%d' % (len(cases), bad))
    for ph in j.get('accept', []):
        if not is_failure_shape(ph):
            print('SELF-TEST-FAIL refused a phrase it must accept: %r' % ph)
            bad += 1
    for ph in j.get('refuse', []):
        if is_failure_shape(ph):
            print('SELF-TEST-FAIL accepted a phrase it must refuse: %r' % ph)
            bad += 1
    print('FAILS-BY-DESIGN-SHAPES accept=%d refuse=%d failed=%d %s' % (
        len(j.get('accept', [])), len(j.get('refuse', [])), bad, 'PASS' if bad == 0 else 'FAIL'))
    return 0 if bad == 0 else 1

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--self-test':
        sys.exit(self_test())
    sys.exit(main())
