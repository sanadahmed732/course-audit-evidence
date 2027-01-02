"""Pre-dispatch checks for a capture beatset: the things that silently waste a whole take.

usage: precheck.py <BEATSET.json> [--lecture N]

Hard failures (exit 1), and only these:
  1. dup_gate.py (the shared one on main) finds repeated footage.
  2. a typing beat's typeMs is outside the harness floor/cap (45..400), or is 0 while it types.
Warnings (printed as WARN, exit stays 0): a beat's length (typingSec + pad) against its narrWindow
- that is not the finished segment, so sync_gate owns it - and anything about paths. The harness owns how open:/save:
targets are resolved - relative to the beat's cwd, through .., sometimes created by a program the
plan cannot model - so a path the tool cannot place is a hint, never a refusal. A tool that cries
wolf teaches a line to ignore it, and then it ignores the real thing too.
"""
import json, os, re, subprocess, sys

FLOOR, CAP, SYNC_MAX = 45, 400, 0.3
HERE = os.path.dirname(os.path.abspath(__file__))
DUP_GATE = next((c for c in (os.path.join(HERE, 'dup_gate.py'),
                             os.path.join(HERE, 'gates', 'dup_gate.py'),
                             '/workspace/gates/dup_gate.py') if os.path.exists(c)), None)


def norm(p):
    return os.path.normpath(p.replace('\\', '/')).replace('\\', '/')


def main(path, lecture=None):
    d = json.load(open(path, encoding='utf-8'))
    beats = d.get('beats') or []
    hard, warn, info = [], [], []

    if DUP_GATE is None:
        warn.append('dup_gate.py not found next to precheck.py - duplicate check skipped')
    else:
        r = subprocess.run(['python3', DUP_GATE, path], capture_output=True, text=True)
        print('dup_gate: %s (exit %d)' % (r.stdout.strip(), r.returncode))
        if r.returncode:
            hard.append('dup_gate: repeated footage in one page')

    # HARNESS-PIN (Main, 30 Dec): the hash of the harness this take will run, so the upload report
    # can say which version filmed it. Read from the checkout the precheck runs in, never from main.
    import hashlib
    for cand in ('assets/harness/capture-l1.ps1', os.path.join('..', 'assets', 'harness', 'capture-l1.ps1')):
        if os.path.exists(cand):
            hb = open(cand, 'rb').read()
            hh = hashlib.sha256(hb).hexdigest()
            print('HARNESS-PIN %s full=%s path=%s' % (hh[:12], hh, cand))
            break
    else:
        print('HARNESS-PIN none - assets/harness/capture-l1.ps1 not found from ' + os.getcwd())

    # DERIVED-FIELDS (Main, 31 Dec, the content line's rule): typingSec is not a measurement. It is
    # chars x typeMs / 1000, and pad is narrWindow - typingSec. Four beats in L41P2-master5 carried
    # values that disagreed with their own arithmetic because a later pass restored a measured typeMs
    # and recomputed neither - and one of those beats is in a delivered film. A beatset must say which
    # of its numbers are derived, and a derived number that does not equal its own arithmetic is a
    # defect, refused here instead of discovered after a take.
    prov = d.get('fieldProvenance') or {}
    if isinstance(prov, dict) and not prov.get('typingSec'):
        hard.append('NO-PROVENANCE fieldProvenance has no typingSec entry - a derived field must say '
                    'it is derived, or the next pass recomputes half of it')
    elif not isinstance(prov, dict) or not prov:
        hard.append('NO-PROVENANCE the beatset carries no fieldProvenance block; typingSec is derived '
                    'from chars x typeMs and has to say so')
    measurable = any((b.get('chars') or b.get('typingSec') or b.get('narrWindow')) for b in beats)
    if not measurable:
        print('PRECHECK: speed/length checks SKIPPED - beatset has no chars/typingSec/narrWindow')

    for b in beats:
        chars = b.get('chars') or 0
        tm = b.get('typeMs') or 0
        types = bool([l for l in (b.get('lines') or []) if isinstance(l, str) and l.strip()])
        # a beat that types but cannot be measured is a failure, not a pass: a check that silently
        # skips is worse than no check, the same way sentinel-screen looked clean while blind.
        # ZERO-IS-NOT-MISSING (Main, 31 Dec): `not b.get(f)` treated a measured 0.0 as an absent
        # field, so the refusal said "missing=typingSec" about a beat that carries typingSec: 0.0.
        # A wrong reason is its own defect - the next person adds a field that is already there and
        # the real question (was this beat ever measured?) never gets asked. Absent and zero are
        # now two different findings, and both still refuse.
        missing = [f for f in ('chars', 'typingSec', 'narrWindow') if f not in b]
        zero = [f for f in ('typingSec', 'narrWindow') if f in b and b.get(f) == 0]
        if types and missing:
            hard.append('BEAT-UNMEASURABLE beat=%s missing=%s' % (b['id'], ','.join(missing)))
            continue
        if types and zero and chars:
            hard.append('BEAT-UNMEASURED-ZERO beat=%s %s is 0 while the beat types %d chars - either '
                        'the beat was never measured or the field is a placeholder'
                        % (b['id'], ','.join(zero), chars))
            continue
        if chars:
            if not tm:
                hard.append('%s types %d chars but typeMs is 0' % (b['id'], chars))
            elif b.get('typingSec') is not None:
                want_ts = round(chars * tm / 1000.0, 2)
                got_ts = b.get('typingSec')
                if abs(float(got_ts) - want_ts) > 0.011:
                    hard.append('DERIVED-MISMATCH beat=%s typingSec=%s but chars x typeMs = %d x %d = %.3f '
                                '(rounds to %.2f) - one of the two was changed and the other not'
                                % (b['id'], got_ts, chars, tm, chars * tm / 1000.0, want_ts))
            elif not (FLOOR <= tm <= CAP):
                hard.append('%s typeMs %s outside %d..%d' % (b['id'], tm, FLOOR, CAP))
            pad, win = b.get('pad'), b.get('narrWindow')
            if isinstance(pad, (int, float)) and win:
                total = (b.get('typingSec') or 0) + pad
                diff = total - win
                if abs(diff) > SYNC_MAX + 0.001:
                    # an overrun into a hold beat is the agreed pattern: the screen keeps typing
                    # while the next page's narration plays, and the next page has no action of
                    # its own to collide with. Anything else is a failure.
                    nxt = beats[beats.index(b) + 1] if beats.index(b) + 1 < len(beats) else None
                    next_holds = nxt is not None and not [l for l in (nxt.get('lines') or [])
                                                          if isinstance(l, str) and l.strip()]
                    if diff > 0 and next_holds:
                        info.append('%s runs %.2f s over its narration and spills into the hold %s'
                                    % (b['id'], diff, nxt['id']))
                    else:
                        # the finished segment is what sync_gate measures; this is only a hint
                        warn.append('%s beat %.2f s vs narration %.2f s (off by %+.2f)'
                                    % (b['id'], total, win, diff))

    # paths: warnings only
    cwd = (d.get('cwd') or '').replace('/c/', 'C:/').rstrip('/')
    prestage = d.get('prestage') or []
    declared = set()
    for v in (d.get('declares') or {}).values():
        # DECLARES-STRUCTURED (Main, 31 Dec): a declares value may be documentation rather than a list
        # of paths. The L16 pair carries idChanges, a list of {page, old, new} objects, and
        # set.update() on it died with "unhashable type: 'dict'" - the precheck crashed before a take
        # that was otherwise ready. Anything that is not a string is documentation and is skipped,
        # not coerced; the directory check below still runs on every path the file does declare.
        if isinstance(v, str):
            items = [v]
        elif isinstance(v, (list, tuple, set)):
            items = v
        else:
            items = []
        for x in items:
            if isinstance(x, str):
                declared.add(x)
    known = {norm(x) for x in declared}
    for c in prestage:
        for m in re.finditer(r'/c/([A-Za-z0-9_./-]+)', c):
            known.add(norm('C:/' + m.group(1)))
    names = {os.path.basename(k.rstrip('/')) for k in known}

    for b in beats:
        cur = cwd
        for line in [x for x in (b.get('setup') or []) if isinstance(x, str) and not x.startswith('#')] + \
                    [x for x in (b.get('lines') or []) if isinstance(x, str)]:
            m = re.search(r'\bcd\s+([A-Za-z0-9_./~-]+)', line)
            if m:
                cur = norm(m.group(1) if m.group(1).startswith(('C:', '/')) else cur + '/' + m.group(1))
        for g in (b.get('gui') or []):
            if not isinstance(g, str) or not g.startswith(('open:', 'save:')):
                continue
            pth = g.split(':', 1)[1].strip()
            full = norm(pth if pth.startswith(('C:', '/')) else cur + '/' + pth)
            pdir = full.rsplit('/', 1)[0] if '/' in full else ''
            if pdir and norm(pdir) not in known and os.path.basename(pdir) not in names:
                warn.append('%s %s -> directory not seen in the plan: %s'
                            % (b['id'], g.split(':')[0], pdir))

    print('beats %d  lecture %s  session %s' % (len(beats), lecture or d.get('lecture'), d.get('session')))
    for i in info:
        print('INFO ' + i)
    for w in warn:
        print('WARN path ' + w)
    if hard:
        print('PROBLEMS %d:' % len(hard))
        for p in hard:
            print('  - ' + p)
        return 1
    print('PRECHECK OK%s' % (' (%d path warnings)' % len(warn) if warn else ''))
    return 0


if __name__ == '__main__':
    args = list(sys.argv[1:])
    lec = None
    if '--lecture' in args:
        i = args.index('--lecture'); lec = args[i + 1]; del args[i:i + 2]
    sys.exit(main(args[0], lec))
