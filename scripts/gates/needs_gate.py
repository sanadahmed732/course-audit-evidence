#!/usr/bin/env python3
"""needs_gate.py - refuse a lecture whose env installs less than its code imports.

Main, 30 Dec: "needs.txt must be a superset of the modules the lecture's own
requirements.txt names, and verify must import every one that the code imports."

Why this exists. Lecture 42 part one shipped a needs.txt with one word in it,
`deltalake`. The env gate installed it, verified `python -c "import deltalake"`,
logged ENV-OK - and the film died four minutes later on
`ModuleNotFoundError: No module named 'pyarrow'`, because shop.py imports pyarrow
and nothing had ever asked for it. The gate passed on the question it was told to
ask. This gate asks the question the film will ask.

What it checks, per lecture folder (assets/lNN):
  1. Every distribution named in the lecture's own requirements.txt (the one the
     start script writes into the lecture folder) is named in needs.txt.
  2. Every third-party module imported by the lecture's code - the shipped .py
     files and the .py files the start script embeds - is provided by needs.txt,
     either directly or as the extra of an entry (pyiceberg[pyarrow] provides
     pyarrow).

A lecture with no needs.txt passes only when it imports nothing third-party.
Modules the lecture itself writes (shop.py, medallion.py, ...) are not
requirements; stdlib is not a requirement. A module the lecture names as a
`.py` file anywhere in its own text is one the learner writes on camera, so it
is not a requirement either - that is how `check_lecture_38.py` imports
`diagnose` and `investigate`, and how `check_prices.py` imports `prices`.

usage: needs_gate.py [ASSETS_DIR ...]        default: assets/
Exit 0 = every lecture covered. Exit 1 = at least one gap, printed as
`NEEDS-GAP <lecture> <module> not provided by needs.txt`.
"""
import ast
import os
import re
import sys

STDLIB = set(getattr(sys, 'stdlib_module_names', ())) | {
    # The gate must not judge a 3.14 lecture with the 3.10 interpreter that happens to run it:
    # tomllib is stdlib from 3.11 and is absent from 3.10's stdlib_module_names, so a lecture
    # that reads a config with it was refused as if it were a missing dependency.
    'tomllib', 'graphlib', 'zoneinfo', 'wsgiref',
}

EMBEDDED = re.compile(r"FILES\[['\"]([^'\"]+)['\"]\]\s*=\s*r?'''(.*?)'''", re.S)


def _string_value(node, consts):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name) and node.id in consts:
        return consts[node.id]
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        a = _string_value(node.left, consts)
        b = _string_value(node.right, consts)
        if a is not None and b is not None:
            return a + b
    return None


def embedded_files(src):
    """The files a start script writes, whichever shape it uses.

    The old shape is FILES['name'] = r'''...'''. Lecture 16 builds a dict instead -
    project = {"needs.txt": NEEDS, "parts/orders.py": ORDERS, ...} with the bodies in
    module-level constants - and the regex above saw none of it, so this gate read no
    needs.txt at all and called every third-party import a gap (31 Dec: it refused a
    lecture whose needs.txt was right there in its start script).
    """
    out = {}
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return out
    consts = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            v = _string_value(node.value, consts)
            if v is not None:
                consts[node.targets[0].id] = v
    for node in tree.body:
        if not isinstance(node, ast.Assign) or not isinstance(node.value, ast.Dict):
            continue
        for k, v in zip(node.value.keys, node.value.values):
            name = _string_value(k, consts) if k is not None else None
            body = _string_value(v, consts)
            if name and body is not None:
                out[name] = body
    for fname, body in EMBEDDED.findall(src):
        out.setdefault(fname, body)
    return out


def entries(text):
    """requirement lines -> {dist: set(provided module names)}"""
    out = {}
    for raw in text.splitlines():
        line = raw.split('#', 1)[0].strip()
        if not line:
            continue
        name = re.split(r'[<>=!~;\s\[]', line, 1)[0].lower().replace('-', '_')
        if not name:
            continue
        extras = set()
        m = re.search(r'\[([^\]]*)\]', line)
        if m:
            extras = {e.strip().lower().replace('-', '_') for e in m.group(1).split(',') if e.strip()}
        out.setdefault(name, set()).update({name} | extras)
    return out


def imports_of(src):
    mods = set()
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                mods.add(a.name.split('.')[0])
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module:
                mods.add(node.module.split('.')[0])
    return mods


def check_lecture(path):
    name = os.path.basename(path)
    py = [f for f in os.listdir(path) if f.endswith('.py')]
    local = {f[:-3] for f in py}
    embedded = {}
    for f in py:
        try:
            src = open(os.path.join(path, f), encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        embedded.update(embedded_files(src))
    local |= {f[:-3] for f in embedded if f.endswith('.py')}
    # A DIRECTORY THE SCRIPT MAKES IS NOT A REQUIREMENT (31 Dec): parts/ and the src/day_report
    # package are the learner's own code, written on camera. needs.txt can never provide them, so
    # calling them gaps made this gate refuse every lecture of this shape.
    for f in embedded:
        for part in f.split('/')[:-1]:
            part = part.replace('-', '_')
            if part != 'src' and re.fullmatch(r'[A-Za-z_]\w*', part):
                local.add(part)
    for f in py:
        try:
            txt = open(os.path.join(path, f), encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        # the folder the script writes the project into: HERE / "day-report" -> day_report
        for m in re.findall(r'HERE\s*/\s*[\'\"]([A-Za-z_][\w-]*)[\'\"]', txt):
            local.add(m.replace('-', '_'))
    # A module the lecture names as <name>.py is written by the learner on camera.
    for src in [open(os.path.join(path, f), encoding='utf-8', errors='replace').read() for f in py]:
        local |= set(re.findall(r'\b([A-Za-z_]\w*)\.py\b', src))
    for body in embedded.values():
        local |= set(re.findall(r'\b([A-Za-z_]\w*)\.py\b', body))

    imported, unparsed = set(), []
    sources = [(f, open(os.path.join(path, f), encoding='utf-8', errors='replace').read()) for f in py]
    sources += [(f, b) for f, b in embedded.items() if f.endswith('.py')]
    for fname, src in sources:
        mods = imports_of(src)
        if mods is None:
            unparsed.append(fname)
            continue
        imported |= mods
    third = {m for m in imported if m not in STDLIB and m not in local}

    needs_path = os.path.join(path, 'needs.txt')
    needs = {}
    if os.path.exists(needs_path):
        needs = entries(open(needs_path, encoding='utf-8').read())
    elif embedded.get('needs.txt'):
        # A lecture whose needs.txt is written by its start script rather than shipped as a file
        # (lecture 16) still has a needs.txt; read the one the film will actually install from.
        needs = entries(embedded['needs.txt'])
    provided = set().union(*needs.values()) if needs else set()

    req_text = embedded.get('requirements.txt')
    req = entries(req_text) if req_text else {}
    req_dists = set(req)

    gaps = []
    for d in sorted(req_dists - set(needs)):
        gaps.append((d, 'named in the lecture requirements.txt'))
    for m in sorted(third):
        if m not in provided:
            gaps.append((m, 'imported by the lecture code'))
    for fname in unparsed:
        if fname in py:
            gaps.append((fname, 'UNPARSED shipped file - cannot prove its imports'))
        else:
            print('NEEDS-WARN %s %s is a learner file that does not parse yet' % (name, fname))

    return name, sorted(third), sorted(req_dists), gaps


def main(argv):
    roots = argv[1:] or ['assets']
    lectures = []
    for root in roots:
        if not os.path.isdir(root):
            print('NEEDS-GATE-NO-SUCH-DIR %s' % root)
            return 1
        # LECTURE-DISCOVERY (Main, 31 Dec): this used to enumerate assets/lNN only when assets/l42
        # happened to exist, and otherwise treat the root itself as one lecture. On a tree without
        # l42 that meant no lecture folders were scanned at all and the gate printed PASS - a gate
        # that checked nothing and said so in the affirmative. The root is enumerated by shape, and
        # a root that holds neither lecture folders nor anything lecture-shaped FAILS.
        subs = [os.path.join(root, d) for d in sorted(os.listdir(root))
                if d.startswith('l') and os.path.isdir(os.path.join(root, d))]
        if subs:
            lectures += subs
        elif os.path.exists(os.path.join(root, 'needs.txt')) or any(f.endswith('.py') for f in os.listdir(root)):
            lectures.append(root)
        else:
            print('NEEDS-GATE-NO-LECTURES %s - no lNN folders and nothing lecture-shaped in it; '
                  'a gate that checked nothing must not report a pass' % root)
            return 1
    fails = 0
    for path in lectures:
        name, third, req, gaps = check_lecture(path)
        if gaps:
            fails += 1
            for mod, why in gaps:
                print('NEEDS-GAP %s %s not provided by needs.txt (%s)' % (name, mod, why))
        else:
            print('NEEDS-OK %s third_party=%s requirements=%s' % (
                name, ','.join(third) or '-', ','.join(req) or '-'))
    print('NEEDS-GATE %s lectures=%d failing=%d' % ('FAIL' if fails else 'PASS', len(lectures), fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
