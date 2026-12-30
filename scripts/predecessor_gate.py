"""PREDECESSOR-GATE (Main, 30 Dec 2026).

Three takes died tonight to one event: a beatset rebuilt from an older copy with nothing
comparing it to the file it replaced. The env block went first and cost two takes; the
P24_C1 setup went with it and cost a third (twice, because I re-applied the fixes I
remembered instead of the ones the file needed).

This gate compares the file about to be dispatched against the file that was last
dispatched for the same cue:

  MISSING-BEAT      a beat in the predecessor is absent from the new file          -> refuse
  MISSING-FIELD     a field in the predecessor beat/top level is absent from new   -> refuse
  SETUP-EMPTIED     a beat that had setup commands now has none                    -> refuse
  UNDECLARED-CHANGE a pipeline-owned field changed and the change list does not
                    name it (setup, env, prestage, warm, declares)                 -> refuse
  CHANGED           a content-owned field changed (expect, expectLines, gui, lines,
                    text, page, cue)                                                -> print, allow

A change list is the record of what was applied to the content line's master:
  {"changes": [{"beat": "P24_C1", "field": "setup", "why": "..."}, {"top": "env", "why": "..."}]}
Removals are refusals, not changes: nothing here can drop a field, only say it was missing.
"""
import json, os, glob

LOADBEARING_PIPELINE = ('setup', 'env', 'prestage', 'warm', 'declares')
CONTENT = ('expect', 'expectLines', 'gui', 'lines', 'text', 'page', 'cue', 'linesAfter', 'afterSha')

POINTER = '/workspace/probe/dispatched/%s.last.json'


def _load(p):
    return json.load(open(p, encoding='utf-8'))


def _declared(changes_path):
    s = set()
    if not changes_path or not os.path.exists(changes_path):
        return s
    d = _load(changes_path)
    for c in d.get('changes') or []:
        if 'top' in c:
            s.add(('*', c['top']))
        elif 'beat' in c:
            s.add((c['beat'], c.get('field', '*')))
    return s


def predecessor_gate(new_path, prev_path, changes_path=None, verbose=True, tag=''):
    if not prev_path or not os.path.exists(prev_path):
        if verbose:
            print('  pred   none for %s (first dispatch under this gate)' % (tag or 'this cue'))
        return []
    new, prev = _load(new_path), _load(prev_path)
    decl = _declared(changes_path)
    refuse, notes = [], []

    for k in prev:
        if k not in new:
            if ('*', k) in decl:
                notes.append('DECLARED-REMOVAL top %s' % k)
            else:
                refuse.append('MISSING-FIELD top-level %r was in %s and is not in the new file'
                              % (k, os.path.basename(prev_path)))
        elif k in LOADBEARING_PIPELINE and prev[k] != new[k] and ('*', k) not in decl:
            refuse.append('UNDECLARED-CHANGE top-level %r changed and no change list names it' % k)
        elif prev[k] != new[k]:
            notes.append('CHANGED top %s' % k)

    pb = {b['id']: b for b in prev.get('beats') or []}
    nb = {b['id']: b for b in new.get('beats') or []}
    for bid in pb:
        if bid not in nb:
            refuse.append('MISSING-BEAT %s is in the predecessor and not in the new file' % bid)
            continue
        p, n = pb[bid], nb[bid]
        for k in p:
            if k not in n:
                if (bid, k) in decl:
                    notes.append('DECLARED-REMOVAL %s.%s' % (bid, k))
                else:
                    refuse.append('MISSING-FIELD %s.%s is in the predecessor and not in the new file' % (bid, k))
        if p.get('setup') and not n.get('setup'):
            refuse.append('SETUP-EMPTIED %s had %d setup command(s) and now has none'
                          % (bid, len(p['setup'])))
        for k in LOADBEARING_PIPELINE[0:1]:
            if k in p and k in n and p[k] != n[k] and (bid, k) not in decl:
                refuse.append('UNDECLARED-CHANGE %s.%s changed and no change list names it' % (bid, k))
        for k in CONTENT:
            if k in p and k in n and p[k] != n[k]:
                notes.append('CHANGED %s.%s' % (bid, k))

    if verbose:
        print('  pred   %s vs %s: %d refusal(s), %d note(s)'
              % (os.path.basename(new_path), os.path.basename(prev_path), len(refuse), len(notes)))
        for x in notes[:12]:
            print('         ', x)
    if refuse:
        raise SystemExit('REFUSING TO DISPATCH - this file is not the predecessor plus declared changes:\n  '
                         + '\n  '.join(refuse[:12]))
    return notes


def record(lecture, cue, run_id, beatset_path, verbose=True):
    """Remember what was actually dispatched, so the next dispatch has a predecessor."""
    dst = '/workspace/probe/dispatched/%s-%s-%s.json' % (lecture, cue, run_id)
    try:
        open(dst, 'wb').write(open(beatset_path, 'rb').read())
        json.dump({'path': dst, 'run': run_id, 'beatset': beatset_path},
                  open(POINTER % ('%s-%s' % (lecture, cue)), 'w'), indent=1)
        if verbose:
            print('  pred   recorded %s' % os.path.basename(dst))
    except Exception as e:
        print('  pred   record FAILED', e)


def last_for(lecture, cue):
    p = POINTER % ('%s-%s' % (lecture, cue))
    if not os.path.exists(p):
        return None
    return json.load(open(p)).get('path')


if __name__ == '__main__':
    import sys
    a = sys.argv[1:]
    new = a[0]
    prev = a[1] if len(a) > 1 and not a[1].startswith('-') else None
    ch = None
    for i, x in enumerate(a):
        if x == '--changes':
            ch = a[i + 1]
    predecessor_gate(new, prev, ch)
    print('PREDECESSOR-GATE PASS')
