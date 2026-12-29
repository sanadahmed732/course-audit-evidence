#!/usr/bin/env python3
"""Refuse a beatset whose beats repeat the same typed lines inside one page."""
import json, sys
bs = json.load(open(sys.argv[1]))
seen, dups = {}, []
for b in bs['beats']:
    txt = tuple((b.get('lines') or [])) + tuple((b.get('gui') or [])) + tuple((b.get('expectLines') or []))
    if not txt: continue
    key = (b.get('page'), txt)
    if key in seen: dups.append((seen[key], b['id'], b.get('page')))
    else: seen[key] = b['id']
print(json.dumps({'beats': len(bs['beats']), 'duplicates': dups[:10], 'dup_count': len(dups)}))
sys.exit(1 if dups else 0)
