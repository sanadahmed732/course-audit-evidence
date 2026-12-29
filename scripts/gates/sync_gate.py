#!/usr/bin/env python3
"""Sync gate: every segment must match its narration and hold no long silence.
Main, 30 Dec: the silence rule is one rule - nothing 2.0 s or longer at -35 dB, the same
threshold measure_film uses - so a natural pause between sentences is not a defect.
Fails the build (exit 1) instead of warning."""
import json, os, subprocess, sys, re

def dur(p):
    r = subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)

def silences(p, noise='-35dB', d=2.0):
    r = subprocess.run(['ffmpeg','-v','error','-i',p,'-af','silencedetect=noise=%s:d=%s'%(noise,d),'-f','null','-'],
                       capture_output=True, text=True)
    txt = (r.stderr or '')
    starts = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', txt)]
    ends = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', txt)]
    out = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else dur(p)
        out.append((round(s,2), round(e-s,2)))
    return out

def main(cfg_path):
    cfg = json.load(open(cfg_path))
    cues = json.load(open(cfg['cues']))['cues']
    segdir, audio = cfg['segdir'], cfg['audio']
    rows, bad = [], []
    for i, c in enumerate(cues):
        seg = os.path.join(segdir, '%02d-%s.mp4' % (i, c['page']))
        a = os.path.join(audio, str(c['cue']) + '.wav')
        if not os.path.exists(seg):
            rows.append({'cue': c['cue'], 'page': c['page'], 'state': 'missing'}); bad.append((c['cue'],'missing')); continue
        sd, ad = dur(seg), dur(a)
        sil = silences(seg)
        d = round(sd - ad, 3)
        state = 'ok'
        if abs(d) > 0.3: state = 'SYNC'; bad.append((c['cue'], 'sync %.2f' % d))
        if sil: state = ('SILENCE' if state=='ok' else state+'+SILENCE'); bad.append((c['cue'], 'silence %s' % sil[:2]))
        rows.append({'cue': c['cue'], 'page': c['page'], 'seg': round(sd,3), 'audio': round(ad,3),
                     'delta': d, 'silences': sil[:3], 'state': state})
    json.dump(rows, open(cfg['segdir']+'/sync-gate.json','w'), ensure_ascii=False, indent=1)
    print(json.dumps({'segments': len(rows), 'bad': bad[:12], 'bad_count': len(bad)}, ensure_ascii=False))
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
