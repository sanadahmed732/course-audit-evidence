import json, os, re, sys
def norm(p):
    p = p.replace('\\','/')
    return re.sub(r'/+','/',p)
def abspath(base, rel):
    if rel.startswith('/') or re.match(r'^[A-Za-z]:', rel): a=rel
    else: a = base.rstrip('/')+'/'+rel
    a = a.replace('/c/','C:/',1) if a.startswith('/c/') else a
    # collapse ..
    parts=[]
    for seg in a.split('/'):
        if seg=='..': parts and parts.pop()
        elif seg in ('','.'): continue
        else: parts.append(seg)
    if a.startswith('/'): return '/'+ '/'.join(parts) if not a.startswith('/c/') else '/'.join(parts)
    return '/'.join(parts)
def sim(bsfile):
    b=json.load(open(bsfile)); start=b['cwd']
    will=set(); fails=[]; dryCwd=start
    for beat in b['beats']:
        cmds=[str(x) for x in (beat.get('setup') or [])]+[str(x) for x in (beat.get('lines') or [])]
        for g in (beat.get('gui') or []):
            if re.match(r'^open:(.+)$', g): cmds.append(g)
        beatCwd=dryCwd
        # pass1
        for g in (beat.get('gui') or []):
            m=re.match(r'^(save|open):(.+)$', g)
            if m: will.add(abspath(beatCwd, m.group(2)).lower())
        for c in cmds:
            m=re.match(r'^cd\s+([\w./-]+)\s*$', c)
            if m:
                t=m.group(1); beatCwd = t if t.startswith('/') else beatCwd.rstrip('/')+'/'+t
            made=[]
            if re.match(r'^mkdir\s+', c): made += re.match(r'^mkdir\s+(.+)$',c).group(1).split()
            elif re.match(r'^touch\s+', c): made += re.match(r'^touch\s+(.+)$',c).group(1).split()
            elif re.search(r'>\s*([\w./-]+)\s*$', c): made += [re.search(r'>\s*([\w./-]+)\s*$',c).group(1)]
            elif re.match(r'^(cp|mv)\s+', c):
                parts=re.match(r'^(cp|mv)\s+(.+)$',c).group(2).split()
                if len(parts)>=2:
                    dst=parts[-1]
                    if dst in ('.','./') or dst.endswith('/'):
                        for s in parts[:-1]:
                            leaf=s.rstrip('/').split('/')[-1]
                            made.append(leaf if dst in ('.','./') else dst+leaf)
                    else: made.append(dst)
            for mp in made:
                if mp: will.add(abspath(beatCwd, mp).lower())
        for k,v in (b.get('declares') or {}).items():
            if k!=beat['id']: continue
            for dp in (v if isinstance(v,list) else [v]):
                will.add(abspath(beatCwd, str(dp)).lower())
        # pass2
        ran=False; bc=dryCwd
        for c in cmds:
            m=re.match(r'^cd\s+([\w./-]+)\s*$', c)
            if m:
                t=m.group(1); bc = t if t.startswith('/') else bc.rstrip('/')+'/'+t
            needed=[]
            if re.match(r'^open:(.+)$', c): needed.append(re.match(r'^open:(.+)$',c).group(1))
            elif re.match(r'^cat\s+([\w./-]+)', c): needed.append(re.match(r'^cat\s+([\w./-]+)',c).group(1))
            elif not re.match(r'^\s*docker\s', c) and re.search(r'python\s+([\w./-]+\.py)', c): needed.append(re.search(r'python\s+([\w./-]+\.py)',c).group(1))
            elif re.match(r'^cd\s+([\w./-]+)', c) and not ran: needed.append(bc)
            if re.match(r'^python\s', c): ran=True
            for rel in needed:
                a=abspath(bc, rel); key=a.lower()
                ok = key in will
                if not ok: ok = any(k.startswith(key+'/') for k in will)
                if not ok: fails.append('beat %s: missing %s (from: %s)'%(beat['id'], a, c[:80]))
        for c in cmds:
            m=re.match(r'^cd\s+([\w./-]+)\s*$', c)
            if m:
                t=m.group(1); dryCwd = t if t.startswith('/') else dryCwd.rstrip('/')+'/'+t
    return fails
for f in sys.argv[1:]:
    fs=sim(f); print('==',f,'fails',len(fs))
    for x in fs[:15]: print('   ',x)
