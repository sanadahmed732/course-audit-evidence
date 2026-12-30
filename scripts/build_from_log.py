import sys; sys.path.insert(0,"/workspace")
import gh, base64, json, re, sys
FAILSHAPE=re.compile(r'\bWRONG\b|\bFAIL(?:ED|URE|S)?\b|STOPPED:|ERROR\s*=\s*[1-9]|Traceback|\bNo such (?:file|table|bucket|object|key|directory)\b|\bnot found\b|\bnot built yet\b|\brefused\b|\bdenied\b|\binvalid\b|\bmissing\b|\bcannot\b', re.I)
PLAT=re.compile(r'\[Errno\s*\d+\]|\[errno\s*\d+\]|WinError|Windows error', re.I)
RUNTIME=re.compile(r'(\b\d+(?:\.\d+)?\s*(?:seconds?|secs?|sec|ms|minutes?|mins?|hours?|hrs?|MB|GB|KB|bytes)\b)|(\d+(?:\.\d+)?\s*%)|(Processors on this computer)', re.I)
def parse(path, prefix):
    pages={}; cur=None; cmd=None
    for line in open(path, encoding='utf-8', errors='replace').read().split('\n'):
        m=re.match(r'^--- (%s\d+)\s'%prefix, line)
        if m: cur=m.group(1); pages[cur]={'cmds':[]}; cmd=None; continue
        if cur is None: continue
        if line.startswith('$ '):
            cmd={'cmd':line[2:].strip(),'out':[]}; pages[cur]['cmds'].append(cmd); continue
        if line.startswith('typed in ') or line.startswith('PASS - '): continue
        if line.rstrip().endswith('# PLATFORM'): line=line.rsplit('# PLATFORM',1)[0].rstrip()
        if cmd is not None and line.strip(): cmd['out'].append(line.rstrip())
    return pages
def norm(lines):
    out=[]
    for l in lines:
        if PLAT.search(l):
            l=re.sub(r'\[(Errno|errno)\s*\d+\]','',l); l=re.sub(r'\.\s*Detail:.*$','',l)
            l=re.sub(r'\[(Windows|windows) error \d+\].*$','',l); l=re.sub(r'No such file or directory','',l)
            l=re.sub(r'\s+',' ',l).strip()
        out.append(l)
    return out
GATELINE=re.compile(r'^\s*Part (ONE|TWO):\s*\d+\s+of\s+\d+\s+capture pages passed\s*$', re.I)
def cut(lines):
    out=[]
    for l in lines:
        if GATELINE.match(l): continue
        m=re.match(r'^\s*(\d+)\s+of\s+(\d+)\s+passed\s*$', l)
        if m: l='of %s passed' % m.group(2)
        elif RUNTIME.search(l):
            # cut at the label, not just at the number: 'Bytes needed : 6% of the Parquet data'
            # must become 'Bytes needed :', never 'Bytes needed : of the Parquet data', which is a
            # line no program ever prints.
            head, sep, _ = l.partition(':')
            if sep and len(head.strip()) >= 3:
                l = head + ':'   # keep the padding: the film prints 'As text      :'
            else:
                l=re.sub(r'\s*\d+(?:\.\d+)?\s*%','',l)
                l=re.sub(r'\s*\b\d+(?:\.\d+)?\s*(?:seconds?|secs?|sec|ms|MB|GB|KB|bytes)\b.*$','',l)
                l=re.sub(r'(Processors on this computer:)\s*\d+',r'\1',l)
                l=l.rstrip()
        if l and l not in out: out.append(l)
    return out
def key(s):
    t=s.split(); return ' '.join(t[:2])
def build(br, path, logpath, prefix, outfile):
    r=gh.api('https://api.github.com/repos/%s/contents/%s?ref=capture/%s'%(gh.repo,path,br))
    bs=json.loads(base64.b64decode(r['content']).decode())
    pages=parse(logpath, prefix)
    bypage={}
    for b in bs['beats']:
        if b.get('lines'): bypage.setdefault(str(b.get('page')),[]).append(b)
    warn=[]
    for pgid, beats in bypage.items():
        pg=pages.get(pgid)
        if not pg: warn.append('no log %s'%pgid); continue
        cmds=pg['cmds']; used=set(); allow=[]; fbd=[]
        for i,c in enumerate(cmds, start=1):
            out=c['out']
            m=re.search(r'(\d+) of (\d+) passed', '\n'.join(out))
            short = bool(m) and int(m.group(1))<int(m.group(2))
            failish = any(FAILSHAPE.search(l) for l in out)
            if short or (failish and 'check_lecture' not in c['cmd']) or (failish and short):
                allow.append({'n':i,'code':1})
                ph=next((l for l in out if FAILSHAPE.search(l)), None)
                if ph: fbd.append(ph)
        failidx={a['n']: ph for a, ph in zip(allow, fbd)} if len(fbd)==len(allow) else {a['n']: (fbd[0] if fbd else None) for a in allow}
        for b in beats:
            outs=[]; myallow=[]; myfbd=[]
            for j, ln in enumerate(b['lines'], start=1):
                hit=None
                for i,c in enumerate(cmds):
                    if i in used: continue
                    if key(c['cmd'])==key(ln): hit=i; used.add(i); outs.extend(c['out']); break
                if hit is None: warn.append('%s: no log command for %r'%(b['id'],ln)); continue
                if (hit+1) in failidx:
                    myallow.append({'n': j, 'code': 1})
                    if failidx[hit+1]: myfbd.append(failidx[hit+1])
            if outs: b['expectLines']=cut(norm(outs))
            if myallow:
                b['allow_fail']=myallow[0] if len(myallow)==1 else myallow
                b['fails_by_design']=myfbd
            else:
                b.pop('allow_fail',None); b.pop('fails_by_design',None)
    json.dump(bs, open(outfile,'w'), indent=1)
    print(br,'->',outfile,'| warnings',warn)
if __name__=='__main__':
    build(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5])
