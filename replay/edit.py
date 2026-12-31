# Applies ONE edit beat to the tree. Called from the replay script so the shell that runs the
# terminal lines stays the same shell the film would use.
import json, os, re, sys
bs, bid, root = sys.argv[1], sys.argv[2], sys.argv[3]
d = json.load(open(bs, encoding='utf-8'))
b = [x for x in d['beats'] if x['id'] == bid][0]
g = [str(x) for x in (b.get('gui') or [])]
txt = None; num = None; repl = any('+{END}' in v for v in g)
for x in g:
    if x.startswith('typeat:'): txt = x[len('typeat:'):]
    m = re.match(r'^key:(\d+)$', x)
    if m: num = int(m.group(1))
if txt is None or num is None:
    sys.exit('NO-EDIT ' + bid)
f = b.get('file')
if not f: sys.exit('NO-FILE ' + bid)
path = os.path.join(root, f)
os.makedirs(os.path.dirname(path), exist_ok=True)
lines = open(path, encoding='utf-8').read().rstrip('\n').split('\n') if os.path.exists(path) else []
if lines == ['']: lines = []
i = min(max(num - 1, 0), len(lines))
if repl and i < len(lines): lines[i] = txt
else: lines.insert(i, txt)
open(path, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('EDIT %s -> %s line %d %s' % (bid, f, num, 'replace' if repl else 'insert'))
