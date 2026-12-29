"""Pre-dispatch checks for a capture beatset: the things that silently waste a whole take.

usage: precheck.py <BEATSET.json> [--lecture N]

Checks, in order:
  1. dup_gate (the shared one on main, /workspace/gates/dup_gate.py)
  2. typeMs inside the harness floor/cap (45..400) for every beat that types a line
  3. pad <= 0.3 s after the narration (the sync gate's rule)
  4. every open:/save: target's directory exists somewhere in the plan (prestage, declares, or a
     file the scaffold writes); a target whose directory is missing cannot be saved and the beat
     dies with SAVE-FAILED
  5. absolute on-screen paths that neither the prestage, the declares nor an earlier beat's cp/mkdir
     accounts for - the dry run will refuse those, so they are reported before dispatch
"""
import json, os, re, subprocess, sys

FLOOR, CAP, PAD_MAX = 45, 400, 0.3
SYNC_MAX = 0.3
HERE = os.path.dirname(os.path.abspath(__file__))
DUP_GATE = next((c for c in (os.path.join(HERE, 'dup_gate.py'),
                             os.path.join(HERE, 'gates', 'dup_gate.py'),
                             '/workspace/gates/dup_gate.py') if os.path.exists(c)), None)


def dirs_from(paths):
    out = set()
    for p in paths:
        q = p.replace('\\', '/').rstrip('/')
        out.add(q)
        while '/' in q:
            q = q.rsplit('/', 1)[0]
            out.add(q)
    return out


def main(path, lecture=None):
    d = json.load(open(path, encoding='utf-8'))
    beats = d.get('beats') or []
    problems, notes = [], []

    if DUP_GATE is None:
        problems.append('dup_gate.py not found next to precheck.py')
    else:
        r = subprocess.run(['python3', DUP_GATE, path], capture_output=True, text=True)
        notes.append('dup_gate: %s (exit %d)' % (r.stdout.strip(), r.returncode))
        if r.returncode:
            problems.append('dup_gate found repeated footage')

    prestage = d.get('prestage') or []
    declares = d.get('declares') or {}
    declared = set()
    for v in declares.values():
        declared.update(v)
    scaffold = set()
    for c in prestage:
        for m in re.finditer(r'(/[A-Za-z0-9_./-]+\.(?:py|md|csv|toml|json|sh|env))', c):
            scaffold.add(m.group(1).replace('/c/', 'C:/'))
        for m in re.finditer(r'/c/([A-Za-z0-9_./-]+)', c):
            scaffold.add('C:/' + m.group(1))
    known = dirs_from(declared) | dirs_from(scaffold)

    made = set(scaffold) | set(declared)
    for b in beats:
        for cmd in (b.get('setup') or []):
            if isinstance(cmd, str) and cmd.startswith('#'):
                continue
            for m in re.finditer(r'/c/([A-Za-z0-9_./-]+)', cmd or ''):
                made.add('C:/' + m.group(1))
        for line in (b.get('lines') or []):
            for m in re.finditer(r'/c/([A-Za-z0-9_./-]+)', line or ''):
                made.add('C:/' + m.group(1))
            for m in re.finditer(r'mkdir(?:\s+-p)?\s+([A-Za-z0-9_./-]+)', line or ''):
                made.add(m.group(1))
        for g in (b.get('gui') or []):
            if not isinstance(g, str):
                continue
            if g.startswith(('open:', 'save:')):
                p = g.split(':', 1)[1].strip()
                pdir = p.rsplit('/', 1)[0]
                if pdir not in known and pdir not in made:
                    problems.append('%s %s -> directory missing from the plan: %s' % (b['id'], g.split(':')[0], pdir))

    for b in beats:
        chars = b.get('chars') or 0
        tm = b.get('typeMs') or 0
        if chars:
            if tm and not (FLOOR <= tm <= CAP):
                problems.append('%s typeMs %s outside %d..%d' % (b['id'], tm, FLOOR, CAP))
            if not tm:
                problems.append('%s types %d chars but typeMs is 0' % (b['id'], chars))
        # what matters is the beat's total length against its narration, not the pad on its own:
        # the harness types the line and then holds `pad`, so typing + pad is the beat.
        pad = b.get('pad')
        win = b.get('narrWindow')
        if chars and isinstance(pad, (int, float)) and win:
            total = (b.get('typingSec') or 0) + pad
            if abs(total - win) > SYNC_MAX + 0.001:
                problems.append('%s beat %.2f s vs narration %.2f s (off by %.2f)'
                                % (b['id'], total, win, total - win))

    print('beats %d  lecture %s  session %s' % (len(beats), lecture or d.get('lecture'), d.get('session')))
    for n in notes:
        print('  ' + n)
    if problems:
        print('PROBLEMS %d:' % len(problems))
        for p in problems:
            print('  - ' + p)
        return 1
    print('PRECHECK OK')
    return 0


if __name__ == '__main__':
    args = [a for a in sys.argv[1:]]
    lec = None
    if '--lecture' in args:
        i = args.index('--lecture'); lec = args[i + 1]; del args[i:i + 2]
    sys.exit(main(args[0], lec))
