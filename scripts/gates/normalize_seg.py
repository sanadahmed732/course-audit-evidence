#!/usr/bin/env python3
"""Make every segment exactly as long as its narration.

Longer footage is trimmed to the narration; shorter footage holds its last frame
until the last word. No pad after the narration. Run before sync_gate.py."""
import json, os, re, subprocess, sys

FF = 'ffmpeg'

def dur(p):
    r = subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)

def silences(seg, noise='-35dB', mind=2.0):
    """Silent stretches at least `mind` seconds long: [(start, end-or-None), ...]."""
    r = subprocess.run([FF,'-hide_banner','-i',seg,'-af','silencedetect=noise=%s:d=%s' % (noise, mind),
                        '-f','null','-'], capture_output=True, text=True)
    txt = r.stderr
    starts = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', txt)]
    ends   = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', txt)]
    return [(st, ends[i] if i < len(ends) else None) for i, st in enumerate(starts)]

def cut_deadair(seg, mind=2.0, pad=0.25):
    """Remove dead air from INSIDE the segment, before any trimming.

    Trimming from the tail (`-t target`) keeps a silent wait that sits at the head or the middle
    of a segment and throws away the real content at the end instead: 68 s of prompt waits on one
    page of 15/2 would have deleted the page's own footage. Anything silent for 2 s or more is
    cut out here, keeping `pad` seconds of each edge so the typing that follows is not clipped.
    """
    d = dur(seg)
    sil = silences(seg, mind=mind)
    if not sil:
        return 'clean'
    keeps, cur = [], 0.0
    for st, en in sil:
        en = d if en is None else en
        a, b = max(0.0, st + pad), min(d, en - pad)
        if a > cur + 0.05:
            keeps.append((cur, a))
        cur = max(cur, b)
    if cur < d - 0.05:
        keeps.append((cur, d))
    if not keeps:
        return 'all-silent'
    if len(keeps) == 1 and keeps[0][0] <= 0.01 and keeps[0][1] >= d - 0.01:
        return 'clean'
    parts = []
    for i, (a, b) in enumerate(keeps):
        parts.append('[0:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS[v%d]' % (a, b, i))
        parts.append('[0:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS[a%d]' % (a, b, i))
    cat = ''.join('[v%d][a%d]' % (i, i) for i in range(len(keeps)))
    parts.append('%sconcat=n=%d:v=1:a=1[v][a]' % (cat, len(keeps)))
    tmp = seg + '.da.mp4'
    subprocess.run([FF,'-y','-v','error','-i',seg,'-filter_complex',';'.join(parts),
                    '-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','18',
                    '-c:a','aac','-b:a','128k','-movflags','+faststart',tmp], check=True)
    os.replace(tmp, seg)
    return 'deadair-%.2fs' % (d - dur(seg))

def fix(seg, target):
    da = cut_deadair(seg)
    if da.startswith('deadair'):
        print('  %s %s' % (os.path.basename(seg), da))
    d = dur(seg)
    if abs(d - target) <= 0.05:
        return 'ok', round(d,3), 0.0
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
    final = round(dur(seg), 3)
    # PAD-REPORT (Main, 30 Dec): padding is a cloned last frame plus apad, which is where the
    # film's silence comes from - a segment shorter than its narration is filled, and that fill is
    # invisible in the film's SILENCE_PCT. The amount is recorded per segment and bounded.
    if d < target:
        return 'held', final, round(target - d, 3)
    return 'trimmed', final, -round(d - target, 3)

def main(cfg_path):
    cfg = json.load(open(cfg_path))
    cues = json.load(open(cfg['cues']))['cues']
    rows, changed = [], 0
    for i, c in enumerate(cues):
        seg = os.path.join(cfg['segdir'], '%02d-%s.mp4' % (i, c['page']))
        a = os.path.join(cfg['audio'], str(c['cue']) + '.wav')
        if not os.path.exists(seg):
            rows.append({'cue': c['cue'], 'state': 'missing'}); continue
        st, after, delta = fix(seg, dur(a))
        if st != 'ok': changed += 1
        row = {'cue': c['cue'], 'page': c['page'], 'action': st, 'final': after}
        if delta > 0: row['pad'] = '+%.2fs' % delta
        elif delta < 0: row['trim'] = '-%.2fs' % (-delta)
        if delta > 0.5:
            row['PAD-OVER'] = True
            print('PAD-OVER cue=%s page=%s pad=+%.2fs (limit 0.50)' % (c['cue'], c['page'], delta))
        rows.append(row)
    total = sum((r['final'] - 0) for r in rows if r.get('final'))
    pad_total = sum(float(r['pad'][1:-1]) for r in rows if 'pad' in r)
    pad_pct = (100.0 * pad_total / total) if total else 0.0
    over = [r for r in rows if r.get('PAD-OVER')]
    json.dump(rows, open(cfg['segdir']+'/normalize.json','w'), ensure_ascii=False, indent=1)
    print('TOTAL-PAD=%.2fs / %.1f%% (segments over 0.5 s: %d)' % (pad_total, pad_pct, len(over)))
    print(json.dumps({'segments': len(rows), 'changed': changed, 'pad_total': round(pad_total,2),
                      'pad_pct': round(pad_pct,1), 'pad_over': len(over)}, ensure_ascii=False))
    # NO-SILENT-FILL (Main, 30 Dec): a film whose fill is over 5% is a film of frozen frames.
    if pad_pct > 5.0 or over:
        sys.exit('PAD-GATE-FAIL pad=%.1f%% over-segments=%d (limits: 5%% of the film, 0.5 s per segment)' % (pad_pct, len(over)))

if __name__ == '__main__':
    main(sys.argv[1])
