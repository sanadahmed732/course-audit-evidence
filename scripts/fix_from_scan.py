"""Make a beatset's command beats tell the truth, from the replay rather than from a take.

For every beat that runs a command:
  * run it in the state that beat leaves (replay --stop-at / --run-cmd)
  * set expectLines to the last line that command actually prints
  * if it exits non-zero, declare allow_fail {"n": <index>, "code": <code>} and set
    fails_by_design to the same line - a phrase the command really prints

Writes <beatset>-scanned.json next to the input and prints a summary.

THE PHRASE COMES FROM THE COMMAND THAT FAILS, NOT FROM THE BEAT'S LAST LINE. A two-command
beat ends with the second command's output, and on this course that is usually the success
line of a step that worked - P15_C3 ended "Same as one process: yes" and P23_C3 ended in
narration, while the command that actually failed was the checker before them. Eight beats
declared a phrase that a passing run also prints, and the checker refused all eight.

The general shape, worth remembering for any tool here: a tool that summarises a multi-part
thing by its last part is wrong on every multi-part thing, and it is wrong silently.

    python3 fix_from_scan.py BEATSET.json --kit-dir KIT [--replay replay.py]

WARNING - THE TOOL'S GREEN CAN BE THE TOOL'S OWN REPAIR. This scan runs the beatset's
commands in whatever environment the scanner happens to have. If a module is missing and you
install it to make the scan pass, the scan goes green and the film still dies at the same beat,
because the take runs in a different environment than your shell. L42 was scanned with
`deltalake` installed locally: the scan passed, and the lecture's own take would have failed at
the same import. L40P2 died on `ModuleNotFoundError: pyarrow` at beat 3 with every gate green
before it, because no beatset declared `env` and the ENV gate had nothing to read.

So: the missing module is a fact about the beatset, not about your shell. Declare it in the
beatset's `env` ({needs, verify}) and leave the environment alone. If a scan cannot run without
an install, say so in the output and stop - a scan that needed a repair to go green is not
a green scan.
"""
import json
import os
import subprocess
import sys


def run(replay, bs, kit, extra):
    return subprocess.run([sys.executable, replay, bs, '--kit-dir', kit] + extra,
                          capture_output=True, text=True).stdout


def scan(replay, bs, kit):
    """beat -> {cmd_index: (rc, output)} for every command in the beatset."""
    out = run(replay, bs, kit, ['--exit-scan'])
    res = {}
    cur = None
    for line in out.split('\n'):
        if line.startswith('EXIT-SCAN '):
            parts = line.split()
            beat = parts[1].split('=')[1]
            n = int(parts[2].split('=')[1])
            rc = int(parts[3].split('=')[1])
            res.setdefault(beat, {})[n] = [rc, '']
            cur = (beat, n)
        elif line.startswith('    OUT ') and cur:
            res[cur[0]][cur[1]][1] += line.split('|', 1)[-1].strip() + '\n'
    return res


def main():
    bs_path = sys.argv[1]
    kit = None
    replay = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'replay.py')
    for i, a in enumerate(sys.argv):
        if a == '--kit-dir':
            kit = sys.argv[i + 1]
        if a == '--replay':
            replay = sys.argv[i + 1]
    if not kit:
        print('need --kit-dir')
        return 2
    data = json.load(open(bs_path, encoding='utf-8'))
    scanned = scan(replay, bs_path, kit)

    declared, retracted, texts = [], [], 0
    for b in data.get('beats', []):
        bid = b.get('id')
        if bid not in scanned:
            continue
        codes = scanned[bid]
        # PER-COMMAND and ORDER-SENSITIVE (Main, 30 Dec): the scan runs a beat's commands in
        # order in one tree, so on a two-command beat an exit code can depend on the first
        # command having run. P20_C3 and Q19_C3 both differed from a direct run. Say so in the
        # output rather than in a message - a number a reader cannot stand behind gets believed.
        for n in sorted(codes):
            print('PER-COMMAND %s n=%d rc=%d' % (bid, n, codes[n][0]))
        if len(codes) > 1:
            print('ORDER-SENSITIVE %s: %d commands ran in one tree; re-run any of them directly '
                  '(--stop-at %s --run-cmd "<cmd>") before trusting its exit code'
                  % (bid, len(codes), bid))
        # full output of each command, in order, to take the beat's expected text from,
        # and each command's own tail so a declaration can name the FAILING command's words
        full = ''
        per_cmd = {}
        for n in sorted(codes):
            line = (b.get('lines') or [])[n - 1]
            out = run(replay, bs_path, kit, ['--stop-at', bid, '--run-cmd', line])
            seg = out.split('--- exit', 1)[1] if '--- exit' in out else ''
            full += seg
            tail_n = [l.rstrip() for l in seg.split('\n') if l.strip() and not l.startswith('--- exit')]
            per_cmd[n] = tail_n[-1] if tail_n else ''
        tail = [l.rstrip() for l in full.split('\n')
                if l.strip() and not l.startswith('--- exit')]
        if tail:
            b['expectLines'] = [tail[-1]]
            texts += 1
        # the last command that failed decides the declaration
        # INTERACTIVE-ONLY COMMANDS (found on L40P2 Q16_C3, whose only line is `!!`): history
        # expansion does not exist in a non-interactive shell, so the scan sees 127 "command not
        # found" where the film's terminal repeats the last command and exits 0. Declaring that
        # would be a declaration for a failure that never happens. Leave such beats alone.
        unscan = [n for n in sorted(codes) if any(ch in (b.get('lines') or [])[n - 1] for ch in ('!!', '!$', '!*'))]
        if unscan:
            print('UNSCANNABLE %s: %s' % (bid, ', '.join((b.get('lines') or [])[n - 1] for n in unscan)))
            for n in unscan:
                codes[n][0] = 0
        failed = [n for n in sorted(codes) if codes[n][0] != 0]
        if failed:
            # one failing command -> one object; two or more -> a list (harness 30 Dec)
            decl = [{'n': n, 'code': codes[n][0]} for n in failed]
            b['allow_fail'] = decl[0] if len(decl) == 1 else decl
            # THE PHRASE MUST COME FROM THE COMMAND THAT FAILS (Main, 30 Dec): naming the beat's
            # last line named the SECOND command's success text on P15_C3 and P23_C3 - a phrase
            # that proves nothing because a passing run prints it too.
            b['fails_by_design'] = [per_cmd[failed[0]]] if per_cmd.get(failed[0]) else []
            declared.append((bid, ','.join('%d:%d' % (d['n'], d['code']) for d in decl), 0))
        elif b.get('allow_fail'):
            b.pop('allow_fail', None)
            b.pop('fails_by_design', None)
            retracted.append(bid)

    out_path = bs_path.replace('.json', '-scanned.json')
    json.dump(data, open(out_path, 'w', encoding='utf-8'), indent=1)
    print('command beats with text set: %d' % texts)
    print('declared %d: %s' % (len(declared), ', '.join('%s(n=%s)' % (d[0], d[1]) for d in declared)))
    print('retracted %d: %s' % (len(retracted), ', '.join(retracted) or '-'))
    print('wrote %s' % out_path)
    return 0


if __name__ == '__main__':
    sys.exit(main())
