#!/usr/bin/env python3
"""Build TIMING-L{N}P{P}.json from a take log: one row per beat, measured, never estimated.

Columns, and exactly how each one is read out of the log:

  beat_span        next BEAT_START AT= minus this beat's BEAT_START AT=. For the last beat,
                   the take's last logged time. This is the screen time the beat actually
                   took in this run, which is what a page budget has to be built on.
  typed_to_last_char  last TYPED=... T= inside the beat minus BEAT_START. 0.00 when the beat
                   types nothing (editor beats and pure-narration beats), so it is a
                   diagnostic, never a window.
  cmd_wait         sum of PROMPTWAIT waited= inside the beat. It is ALREADY INSIDE beat_span:
                   the prompt wait happens between BEAT_START and the next BEAT_START, so
                   never add it to beat_span.
  required_window  = beat_span. The window the beat needs to film as it did.
  audio_window     the narration window the beatset gave this beat (narrWindow).

Earlier versions measured required_window from the last TYPED event only. 65 of 43/1's 84
beats type nothing, so they measured 0.00 and the total came out 411 s against a 847 s take.
That number was wrong; beat_span replaces it.

Usage: timing_from_log.py <run.log> <beatset.json> <out.json> [--run <id>]
"""
import json, re, sys

def rows(log_path, beatset_path, run_id=''):
    bs = json.load(open(beatset_path))
    win = {b['id']: float(b.get('narrWindow') or 0) for b in bs['beats']}
    kind = {}
    for b in bs['beats']:
        gui = ' '.join(g for g in (b.get('gui') or []) if isinstance(g, str))
        kind[b['id']] = 'editor' if ('open:' in gui or 'typeat:' in gui) else 'terminal'
    order, first, last, wait, tmax = [], {}, {}, {}, 0.0
    cur = None
    for l in open(log_path, encoding='utf-8', errors='replace'):
        # only the beat's own clock events count: a MINTTYRC line carries a T= on a different
        # base, and one of them made the last beat's span 4 586 s too long.
        if re.search(r'BEAT_START=|TYPED=|GUI=typeat len=', l):
            for m in re.finditer(r'T=([\d.]+)', l):
                tmax = max(tmax, float(m.group(1)))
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
    for i, bid in enumerate(order):
        end = first[order[i + 1]] if i + 1 < len(order) else max(tmax, last[bid])
        span = round(end - first[bid], 2)
        out.append({'beat_id': bid, 'kind': kind.get(bid, 'terminal'),
                    'typed_to_last_char': round(last[bid] - first[bid], 2),
                    'cmd_wait': round(wait[bid], 2),
                    'required_window': span,
                    'audio_window': round(win.get(bid, 0.0), 2),
                    'run_id': run_id})
    return out

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    run = ''
    if '--run' in sys.argv:
        run = sys.argv[sys.argv.index('--run') + 1]
    r = rows(args[0], args[1], run)
    json.dump(r, open(args[2], 'w'), ensure_ascii=False, indent=1)
    over = [x for x in r if x['required_window'] > x['audio_window'] + 0.05]
    print('beats=%d  over_audio=%d  total_required=%.2f  total_audio=%.2f  excess=%.2f'
          % (len(r), len(over), sum(x['required_window'] for x in r),
             sum(x['audio_window'] for x in r),
             sum(x['required_window'] - x['audio_window'] for x in over)))
