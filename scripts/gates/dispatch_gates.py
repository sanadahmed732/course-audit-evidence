#!/usr/bin/env python3
"""dispatch_gates.py - every dispatch-time gate, called by name, in one place in the repo.

Before this file existed the gates lived in scripts/ and scripts/gates/ and were called from
nothing in the tree: harness_lint, predecessor_gate, env_gate and needs_gate ran only because a
dispatcher outside the repository happened to call them, so a reader of the repo saw no coverage
and any other dispatcher got none of it. A gate whose only call site is somebody's laptop is a
gate that does not run.

usage:
  python3 scripts/gates/dispatch_gates.py --beatset B.json --lecture 41 --cue GUI-L41P2
          [--assets assets] [--harness NEW.ps1 [--baseline OLD.ps1]] [--changes changes.json]

Runs, in this order, and stops at the first failure:
  HARNESS-LINT  scripts/harness_lint.py       (when --harness is given)
  PRECHECK      scripts/gates/precheck.py
  ENV-GATE      scripts/gates/env_gate.py
  NEEDS-GATE    scripts/gates/needs_gate.py
  PRED-GATE     scripts/predecessor_gate.py   (when the dispatch record directory exists)

A gate that cannot run is a FAILURE, not a skip. Exit 0 only when every gate ran and came back
clean, printed as `DISPATCH-GATES PASS gates=N`. Any failure prints `DISPATCH-GATE-FAIL <GATE>`
with the gate's own output above it, so a failed dispatch names the gate and the input.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)


def _arg(name, default=None):
    a = sys.argv
    if name in a:
        return a[a.index(name) + 1]
    return default


def run_gate(name, cmd):
    print('--- %s' % name)
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    if out:
        print(out)
    if r.returncode != 0:
        print('DISPATCH-GATE-FAIL %s rc=%d' % (name, r.returncode))
        return False
    return True


def main():
    beatset = _arg('--beatset')
    lecture = _arg('--lecture')
    cue = _arg('--cue')
    assets = _arg('--assets', 'assets')
    harness = _arg('--harness')
    baseline = _arg('--baseline')
    changes = _arg('--changes')
    if not beatset or not lecture or not cue:
        print('usage: dispatch_gates.py --beatset B.json --lecture NN --cue CUE [--assets DIR] '
              '[--harness F.ps1 [--baseline F.ps1]] [--changes C.json]')
        return 2
    if not os.path.exists(beatset):
        print('DISPATCH-GATE-FAIL BEATSET-MISSING %s' % beatset)
        return 1

    ran = 0
    if harness:
        if not os.path.exists(harness):
            print('DISPATCH-GATE-FAIL HARNESS-LINT input %s does not exist - a lint that cannot read '
                  'the file has not passed' % harness)
            return 1
        cmd = [sys.executable, os.path.join(ROOT, 'harness_lint.py'), harness]
        if baseline:
            cmd += ['--baseline', baseline]
        if not run_gate('HARNESS-LINT', cmd):
            return 1
        ran += 1

    # PRECHECK judges the beatset itself: duplicated footage and a typing speed the harness cannot
    # honour. It runs before the env gate because a beatset defect wastes a take whatever the runner
    # has installed.
    if not run_gate('PRECHECK', [sys.executable, os.path.join(HERE, 'precheck.py'), beatset, '--lecture', str(lecture)]):
        return 1
    ran += 1
    if not run_gate('ENV-GATE', [sys.executable, os.path.join(HERE, 'env_gate.py'), beatset, assets]):
        return 1
    ran += 1
    if not run_gate('NEEDS-GATE', [sys.executable, os.path.join(HERE, 'needs_gate.py'), assets]):
        return 1
    ran += 1

    # PRED-GATE compares the file about to go out with the file last dispatched for this cue. It
    # needs a record directory; an absent one refuses inside predecessor_gate rather than passing.
    # --skip-pred exists for a runner, which has no record directory: it prints the skip, and a skip
    # is never counted as a gate that passed.
    if '--skip-pred' in sys.argv:
        print('--- PRED-GATE')
        print('PRED-GATE SKIPPED-BY-FLAG - no dispatch record in this checkout; this gate did NOT run '
              'and is not counted in gates=N')
        print('DISPATCH-GATES PASS gates=%d pred=skipped' % ran)
        return 0
    print('--- PRED-GATE')
    try:
        import predecessor_gate as pg
        prev = pg.last_for(str(lecture), cue)
        refusals = pg.predecessor_gate(beatset, prev, changes, tag='%s-%s' % (lecture, cue))
    except SystemExit as e:
        print(str(e))
        print('DISPATCH-GATE-FAIL PRED-GATE')
        return 1
    except Exception as e:
        print('PRED-GATE-ERROR %s' % e)
        print('DISPATCH-GATE-FAIL PRED-GATE')
        return 1
    if refusals:
        # predecessor_gate() RETURNS THE NOTES and raises SystemExit on a refusal (31 Dec): a gate that
        # treated a returned note as a refusal refused every dispatch whose beatset had changed a
        # content field - the 23 expectLines this lecture deliberately moved made the take undispatched.
        # A note is a change somebody made on purpose; a refusal is one nobody declared.
        for r in refusals:
            print('  PRED-NOTE %s' % (r,))
        print('PRED-GATE PASS notes=%d' % len(refusals))
    ran += 1

    print('DISPATCH-GATES PASS gates=%d' % ran)
    return 0


if __name__ == '__main__':
    sys.exit(main())
