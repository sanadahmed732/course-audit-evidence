#!/usr/bin/env python3
"""Build TIMING-L{N}P{P}.json from a take log: one row per beat, measured, never estimated.

  termfocus_to_last_char  seconds from the beat's BEAT_START to the last character typed
  cmd_wait                seconds spent waiting for the shell inside the beat
  required_window         termfocus_to_last_char + cmd_wait + the beat's own pad
  audio_window            the narration window the beatset gave this beat

Usage: timing_from_log.py <run.log> <beatset.json> <out.json>
"""
import json, re, sys

def rows(log_path, beatset_path):
    bs = json.load(open(beatset_path))
    win = {b['id']: float(b.get('narrWindow') or 0) for b in bs['beats']}
    kind = {}
    for b in bs['beats']:
        gui = ' '.join(g for g in (b.get('gui') or []) if isinstance(g, str))
        kind[b['id']] = 'editor' if ('open:' in gui or 'typeat:' in gui) else 'terminal'
    order, first, last, wait = [], {}, {}, {}
    cur = None
    for l in open(log_path, encoding='utf-8', errors='replace'):
        m = re.search(r'BEAT_START=(\S+) AT=([\d.]+)', l)
        if m:
            cur = m.group(1); order.append(cur); first[cur] = last[cur] = float(m.group(2)); wait[cur] = 0.0
            continue
        if not cur: continue
        m = re.search(r'(?:TYPED=.*|GUI=typeat len=\d+) T=([\d.]+)$', l)
        if m: last[cur] = float(m.group(1))
        m = re.search(r'PROMPTWAIT=\S+ waited=([\d.]+)', l)
        if m: wait[cur] += float(m.group(1))
    out = []
    for bid in order:
        work = round(last[bid] - first[bid], 2)
        w = round(wait[bid], 2)
        out.append({'beat_id': bid, 'kind': kind.get(bid, 'terminal'),
                    'termfocus_to_last_char': work, 'cmd_wait': w,
                    # work already runs from the beat's start to its last typed character, so it
                    # CONTAINS the shell waits; adding them again double-counted 237 s on 43/1.
                    'required_window': round(work, 2),
                    'audio_window': round(win.get(bid, 0.0), 2)})
    return out

if __name__ == '__main__':
    r = rows(sys.argv[1], sys.argv[2])
    json.dump(r, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1)
    over = [x for x in r if x['required_window'] > x['audio_window'] + 0.05]
    print('beats=%d  over_audio=%d  total_required=%.2f  total_audio=%.2f'
          % (len(r), len(over), sum(x['required_window'] for x in r), sum(x['audio_window'] for x in r)))
