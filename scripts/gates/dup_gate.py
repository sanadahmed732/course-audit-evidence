#!/usr/bin/env python3
"""Refuse a beatset whose beats repeat the same footage inside one page.

Two beats are a repeat when everything that decides what reaches the screen is equal:
lines, gui, expectLines, setup, capture, key, typeat, fixtures — every field of the beat
except its id, its page and the timing knobs (typeMs, pad), which change pace, not content.
"""
import json, sys

TIMING = {'id', 'page', 'typeMs', 'pad'}

def signature(b):
    return json.dumps({k: v for k, v in sorted(b.items()) if k not in TIMING},
                      ensure_ascii=False, sort_keys=True)

def main(path):
    bs = json.load(open(path))
    seen, dups = {}, []
    for b in bs['beats']:
        key = (b.get('page'), signature(b))
        if key in seen:
            dups.append([seen[key], b['id'], b.get('page')])
        else:
            seen[key] = b['id']
    print(json.dumps({'beats': len(bs['beats']), 'duplicates': dups[:10], 'dup_count': len(dups)}))
    return 1 if dups else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
