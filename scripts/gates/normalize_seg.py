#!/usr/bin/env python3
"""Make every segment exactly as long as its narration.

Longer footage is trimmed to the narration; shorter footage holds its last frame
until the last word. No pad after the narration. Run before sync_gate.py."""
import json, os, subprocess, sys

FF = 'ffmpeg'

def dur(p):
    r = subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)

def fix(seg, target):
    d = dur(seg)
    if abs(d - target) <= 0.05:
        return 'ok', round(d,3)
    tmp = seg + '.norm.mp4'
    if d > target:
        cmd = [FF,'-y','-v','error','-i',seg,'-t','%.3f'%target,'-c:v','libx264','-preset','veryfast',
               '-crf','18','-c:a','aac','-b:a','128k','-movflags','+faststart',tmp]
    else:
        pad = target - d
        cmd = [FF,'-y','-v','error','-i',seg,'-vf','tpad=stop_mode=clone:stop_duration=%.3f'%pad,
               '-af','apad','-t','%.3f'%target,'-c:v','libx264','-preset','veryfast','-crf','18',
               '-c:a','aac','-b:a','128k','-movflags','+faststart',tmp]
    subprocess.run(cmd, check=True)
    os.replace(tmp, seg)
    return ('trimmed' if d > target else 'held'), round(dur(seg),3)

def main(cfg_path):
    cfg = json.load(open(cfg_path))
    cues = json.load(open(cfg['cues']))['cues']
    rows, changed = [], 0
    for i, c in enumerate(cues):
        seg = os.path.join(cfg['segdir'], '%02d-%s.mp4' % (i, c['page']))
        a = os.path.join(cfg['audio'], str(c['cue']) + '.wav')
        if not os.path.exists(seg):
            rows.append({'cue': c['cue'], 'state': 'missing'}); continue
        st, after = fix(seg, dur(a))
        if st != 'ok': changed += 1
        rows.append({'cue': c['cue'], 'page': c['page'], 'action': st, 'final': after})
    json.dump(rows, open(cfg['segdir']+'/normalize.json','w'), ensure_ascii=False, indent=1)
    print(json.dumps({'segments': len(rows), 'changed': changed}, ensure_ascii=False))

if __name__ == '__main__':
    main(sys.argv[1])
