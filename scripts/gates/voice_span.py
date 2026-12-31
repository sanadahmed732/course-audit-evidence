#!/usr/bin/env python3
"""voice_span.py - how much of a beat's screen time does its narration actually cover?

Main, 31 Dec, from Ahmed's rule ("explain while you type, do not type, sit silent, then explain"):
the films were measured at 65-75 % silence, and the cause is not where the audio sits - it sits at
the beat's start already - it is that a beat carrying a command runs for 30-60 s with 2-6 s of voice.
This reports that per beat, and the aggregate first, because forty of forty under half is a fact
about the script and not forty separate accidents.

    voice_span.py --beatset BS.json --log TAKE.log --narr NARRDIR [--target 0.5] [--json]
    voice_span.py --beatset BS.json --narr NARRDIR        (pre-take: does every beat have a clip?)

What it measures
  span   the beat's real screen time: from its BEAT_START to the next beat's, from the take's log
  voice  the duration of that beat's own narration clip
  cover  voice / span

Findings
  VOICE-SPAN <n> of <m> typing beats under <target> (median cover <x>%)     the aggregate, once
  VOICE-SPAN UNDER-VOICED <beat> span=..s voice=..s cover=..%               one line per beat
  VOICE-SPAN NO-CLIP <beat> - a beat with no narration clip                  pre-take
  VOICE-SPAN EXEMPT <beat> ... reason=<why>                                  declared in the beatset

An exemption is not a silent pass: the beat is still printed, with its numbers and its stated reason,
and it is counted in the aggregate as exempt. A beatset declares one per beat like this:
    "voiceSpan": {"exempt": "two-word command, the output is the point"}

Exit 0 when every typing beat covers at least the target (or is declared exempt), 1 otherwise, 2 when
it cannot read its inputs - a check that cannot measure has not passed.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import statistics


def clip_seconds(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def clips_from(narr):
    """{clip id: seconds} from a directory of wavs or from a MANIFEST.json."""
    out = {}
    if not narr:
        return out
    if os.path.isdir(narr):
        for f in sorted(os.listdir(narr)):
            if f.lower().endswith('.wav'):
                d = clip_seconds(os.path.join(narr, f))
                if d:
                    out[f[:-4]] = d
        m = os.path.join(narr, 'MANIFEST.json')
        if os.path.exists(m):
            for c in json.load(open(m, encoding='utf-8')).get('clips', []):
                out[c['id']] = float(c['duration'])
    elif os.path.exists(narr):
        for c in json.load(open(narr, encoding='utf-8')).get('clips', []):
            out[c['id']] = float(c['duration'])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--beatset', required=True)
    ap.add_argument('--log')
    ap.add_argument('--narr')
    ap.add_argument('--target', type=float, default=0.5)
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    if not os.path.exists(a.beatset):
        print('VOICE-SPAN CANNOT-READ %s' % a.beatset)
        return 2
    bs = json.load(open(a.beatset, encoding='utf-8'))
    beats = bs.get('beats') or []
    clips = clips_from(a.narr)
    if not clips:
        print('VOICE-SPAN CANNOT-READ no narration clips from %r - the coverage of a beat cannot be '
              'measured without its voice' % (a.narr,))
        return 2

    # clip id per beat, the same rule the mux uses
    def cid(b):
        return '%s-c%s' % (b.get('page'), b.get('cue'))

    # PRE-TAKE: every beat needs a clip, or the mux cannot place one
    missing = [b['id'] for b in beats if cid(b) not in clips]
    if missing:
        for m in missing:
            print('VOICE-SPAN NO-CLIP %s' % m)
        print('VOICE-SPAN %d of %d beats have no narration clip' % (len(missing), len(beats)))
        return 1

    if not a.log:
        print('VOICE-SPAN clips=%d beats=%d - every beat has a clip; coverage needs the take log '
              '(--log) because a beat\'s span is what the take actually took' % (len(clips), len(beats)))
        return 0
    if not os.path.exists(a.log):
        print('VOICE-SPAN CANNOT-READ %s' % a.log)
        return 2

    starts = {}
    order = []
    typed = set()
    for line in open(a.log, encoding='utf-8', errors='replace'):
        m = re.search(r'BEAT_START=(\S+) AT=([0-9.]+)', line)
        if m:
            starts[m.group(1)] = float(m.group(2))
            order.append(m.group(1))
        m2 = re.search(r'TYPE-FILL beat=(\S+) perchar=\d+ typedSec=([0-9.]+)', line)
        if m2 and float(m2.group(2)) > 0:
            typed.add(m2.group(1))
    if not order:
        print('VOICE-SPAN CANNOT-READ no BEAT_START lines in %s' % a.log)
        return 2

    rows = []
    for i, bid in enumerate(order):
        if i + 1 >= len(order):
            continue
        span = starts[order[i + 1]] - starts[bid]
        b = next((x for x in beats if x['id'] == bid), None)
        voice = clips.get(cid(b)) if b else None
        if voice is None or span <= 0:
            continue
        rows.append({'beat': bid, 'span': round(span, 2), 'voice': round(voice, 2),
                     'cover': voice / span, 'typing': bid in typed,
                     'exempt': ((b or {}).get('voiceSpan') or {}).get('exempt')})

    typing = [r for r in rows if r['typing']]
    if not typing:
        print('VOICE-SPAN no typing beats in %d beats - nothing to measure, and that is not a pass'
              % len(rows))
        return 2
    under = [r for r in typing if r['cover'] < a.target and not r['exempt']]
    exempt = [r for r in typing if r['exempt']]
    med = statistics.median(r['cover'] for r in typing)
    print('VOICE-SPAN %d of %d typing beats under %d%% (median cover %d%%, target %d%%)%s'
          % (len(under), len(typing), round(a.target * 100), round(med * 100), round(a.target * 100),
             (' [%d exempt]' % len(exempt)) if exempt else ''))
    for r in sorted(under, key=lambda r: r['cover']):
        print('VOICE-SPAN UNDER-VOICED %s span=%.1fs voice=%.2fs cover=%d%%'
              % (r['beat'], r['span'], r['voice'], round(r['cover'] * 100)))
    for r in exempt:
        print('VOICE-SPAN EXEMPT %s span=%.1fs voice=%.2fs cover=%d%% reason=%s'
              % (r['beat'], r['span'], r['voice'], round(r['cover'] * 100), r['exempt']))
    if a.json:
        print(json.dumps(rows, indent=1))
    return 1 if under else 0


if __name__ == '__main__':
    sys.exit(main())
