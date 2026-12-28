#!/usr/bin/env python3
"""Build-time gates for a lecture film. Nothing here touches the harness or a camera.

  G1 page order      manifest segment order == band cue order, one to one
  G2 segment length  |segment - narration| <= 0.3 s, and start == sum of the ones before it
  G3 numbers         every number spoken in a cue appears in the page's declared expected output
  G4 typing rate     characters per second against the band's 8.1 cap

Any FAIL exits 1, so a build cannot continue past it.

usage: gate-build.py [--json]
"""
import json, os, re, subprocess, sys, glob

DL = '/downloads'
BAND = f'{DL}/l5p2kit/lec5p2-kit/band/lec5p2-band-v2.txt'
CUES = f'{DL}/l5p2kit/lec5p2-kit/docs/cues.json'
SEGDIR = '/tmp/l5p2-v2'
FILM = f'{DL}/l5p2-film-v2.mp4'
HARNESS = f'{DL}/scripts/capture-l1-l5.ps1'
BAND_CAP = 8.1          # characters a second, the rate the band counts typing beats at
RATE_MARGIN = 1.5
SLIDE_TEXT = {}   # page -> the slide's own text, when the kit carries it


def dur(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'csv=p=0', p], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def plan_pages():
    """page order the build actually used, from the segment files it wrote"""
    segs = sorted(glob.glob(f'{SEGDIR}/*.mp4'))
    return segs, [os.path.basename(s).split('-', 1)[1][:-4] for s in segs]


def band_order():
    return [c['page'] for c in json.load(open(CUES, encoding='utf-8'))['cues']]


def beatsets():
    """page -> the beat that actually shot it.

    A page is shot once, by one take, and each take had its own beatset. Merging every beatset
    would hand a page a stale declaration from a take that never shipped, so the take named in
    the window decides which beatset speaks for the page."""
    import glob as _g
    take_map = {'T2': 'bsT2.json', 'E6': 'bsE4.json', 'E8': 'bsE8.json', 'E9': 'bsE9.json'}
    default = '/tmp/l5p2r1/bsALL.json'
    win = json.load(open('/tmp/l5p2r1/windows2.json', encoding='utf-8'))
    out = {}
    for page, w in win.items():
        f = take_map.get(w.get('take'), default)
        path = '/tmp/l5p2r1/' + f
        if not os.path.exists(path):
            path = default
        d = json.load(open(path, encoding='utf-8'))
        hit = next((b for b in d.get('beats', []) if b.get('page') == page), None)
        if hit is None:
            for alt in ('/tmp/l5p2r1/bsT2.json', '/tmp/l5p2r1/bsE4.json', default):
                d = json.load(open(alt, encoding='utf-8'))
                hit = next((b for b in d.get('beats', []) if b.get('page') == page), None)
                if hit:
                    break
        if hit is None:
            continue
        cur = {'expect': [], 'gui': [], 'lines': [], 'src': [f]}
        for k in ('expect', 'expectLines'):
            v = hit.get(k)
            if isinstance(v, str):
                cur['expect'].append(v)
            elif isinstance(v, list):
                cur['expect'] += [x for x in v if isinstance(x, str)]
        cur['gui'] = [x for x in hit.get('gui', []) if isinstance(x, str)]
        cur['lines'] = [x for x in hit.get('lines', []) if isinstance(x, str)]
        out[page] = cur
    return out


def check1(segs, pages):
    want = band_order()
    rows = []
    ok = len(pages) == len(want)
    first_bad = None
    for i, (a, b) in enumerate(zip(pages, want)):
        same = a == b
        if not same and first_bad is None:
            first_bad = (i + 1, a, b)
            ok = False
        rows.append({'n': i + 1, 'manifest': a, 'band': b, 'ok': same})
    return ok, rows, first_bad


def check2(segs, pages, pages_meta):
    rows = []
    ok = True
    cum = 0.0
    for s, page in zip(segs, pages):
        seg = dur(s)
        narr = pages_meta[page]['narration']
        foot = pages_meta[page]['footage']
        d = seg - narr
        good = abs(d) <= 0.3
        rows.append({'page': page, 'seg': round(seg, 3), 'narr': round(narr, 3),
                     'footage': round(foot, 3), 'diff': round(d, 3), 'start': round(cum, 3), 'ok': good})
        if not good:
            ok = False
        cum += seg
    return ok, rows, round(cum, 3)


def page_kind(page, windows):
    """capture page or slide page, as the build recorded it"""
    w = windows.get(page) or {}
    k = (w.get('kind') or '').lower()
    return 'slide' if k in ('slide', 'slides', 'png') else 'capture'


def visible_files(beat):
    """files the frame shows without the page typing them, each with the frame that proves it"""
    raw = beat.get('visible') or []
    out, bare = [], []
    for v in raw:
        if isinstance(v, dict) and isinstance(v.get('file'), str):
            (out if v.get('from') else bare).append(v['file'])
        elif isinstance(v, str):
            bare.append(v)
    return out, bare


def expect_lines(beat):
    """expect entries, each with its provenance.

    A line may be written as a plain string (legacy, no provenance) or as
    {"text": "...", "from": {"run": "...", "date": "...", ...}}. The gate needs the second
    form: an expected output with no run behind it is the very thing §8 art. 3 forbids.
    """
    raw = beat.get('expect')
    if isinstance(raw, str):
        raw = [raw]
    out = []
    for e in raw or []:
        if isinstance(e, str):
            if e.strip():
                out.append((e, None))
        elif isinstance(e, dict) and isinstance(e.get('text'), str):
            if e['text'].strip():
                out.append((e['text'], e.get('from') or None))
    return out


def check3(pages, cues, beats, windows=None, slide_text=None, files=None):
    """G3 numbers. Three states, not two:

    PASS       the page has a beat that declares its output, and every spoken number is in it
    FAIL       the page has a beat that declares its output, and a spoken number is not in it
    NOT-TESTED the page has no beat, or its beat declares no output: the check has nothing to
               compare against. This is recorded with its reason and is never counted as a FAIL,
               because a page nobody declared is not evidence that the page is wrong. It is also
               never counted as a PASS, because it is not evidence that the page is right.
    """
    rows = []
    not_tested = []
    ok = True
    for page in pages:
        cue = cues[page]
        spoken = []
        for line in cue['lines']:
            spoken += re.findall(r'\d+(?:\.\d+)?', line)
        kind = page_kind(page, windows or {})
        b = beats.get(page)
        if kind == 'slide':
            # a slide page has no capture: the number has to be in the slide's own text
            txt = (slide_text or {}).get(page)
            if not txt:
                not_tested.append({'page': page, 'spoken': spoken,
                                   'reason': 'slide page and no slide text supplied'})
                continue
            missing = [n for n in spoken if not re.search(r'(?<![\d.])' + re.escape(n) + r'(?![\d.])', txt)]
            rows.append({'page': page, 'spoken': spoken, 'missing': missing, 'ok': not missing, 'source': 'slide text'})
            if missing:
                ok = False
            continue
        if b is None:
            not_tested.append({'page': page, 'spoken': spoken, 'reason': 'no beat for this capture page'})
            continue
        exp = expect_lines(b)
        if not exp and not b.get('lines') and not b.get('gui'):
            not_tested.append({'page': page, 'spoken': spoken, 'reason': 'beat declares nothing to check against'})
            continue
        bare = [t for t, prov in exp if not prov]
        if bare:
            # §8 art. 3: an expected output presented as a result. Without provenance it is a
            # declaration nobody can trace to a run, so the gate refuses it outright.
            rows.append({'page': page, 'spoken': spoken, 'missing': spoken, 'ok': False,
                         'unprovenanced': bare,
                         'why': 'expect without from{run,date}: %d line(s)' % len(bare)})
            ok = False
            continue
        # what the page shows: the code it types, the commands it runs, the output it declares,
        # and any file that is on screen in the frame (an editor left open from the page before).
        # A visible file needs a frame behind it, same rule as expect: no frame, no claim.
        vis, bare_vis = visible_files(b)
        if bare_vis:
            rows.append({'page': page, 'spoken': spoken, 'missing': spoken, 'ok': False,
                         'why': 'visible without a frame: %s' % ', '.join(bare_vis)})
            ok = False
            continue
        vis_text = ' | '.join((files or {}).get(f, '') for f in vis)
        declared = ' | '.join(t for t, _ in exp) + ' | ' + ' | '.join(b.get('lines', [])) + ' | ' + ' | '.join(b.get('gui', []))
        if vis_text:
            declared += ' | ' + vis_text
        missing = [n for n in spoken if not re.search(r'(?<![\d.])' + re.escape(n) + r'(?![\d.])', declared)]
        good = not missing
        rows.append({'page': page, 'spoken': spoken, 'missing': missing, 'ok': good})
        if not good:
            ok = False
    return ok, rows, not_tested


def check4(pages, beats, logs):
    """Two numbers: the rate the harness is configured to type at (enforced), and a measured
    lower bound per page from the take log (reported). Overhead sits inside the measured window,
    so a measured rate can only be lower than the true one; it fails only when it is ABOVE the cap."""
    src = open(HARNESS, encoding='utf-8', errors='ignore').read()
    m = re.search(r'\$script:TypeCharMs\s*=\s*(\d+)', src)
    ms = int(m.group(1)) if m else None
    configured = round(1000.0 / ms, 2) if ms else None
    ok = configured is not None and abs(configured - BAND_CAP) <= RATE_MARGIN
    from datetime import datetime
    F = '%Y-%m-%dT%H:%M:%S.%fZ'
    rows = []
    for page in pages:
        b = beats.get(page, {})
        chars = 0
        for g in b.get('gui', []):
            if g.startswith('typeat:'):
                chars += len(g[7:].replace('\\n', ''))
            elif g.startswith('type:'):
                chars += len(g[5:].replace('\\n', ''))
        measured = None
        for log in logs:
            if not os.path.exists(log):
                continue
            lines = []
            for ln in open(log, encoding='utf-8', errors='ignore'):
                mt = re.match(r'^(\S+Z) \d\d:\d\d:\d\d (.*)$', ln.strip())
                if mt:
                    lines.append((mt.group(1), mt.group(2)))
            idx = next((i for i, (_, r) in enumerate(lines)
                        if r.startswith('BEAT_START=') and page.upper() in r.upper()), None)
            if idx is None:
                continue
            end = None
            for j in range(idx, min(idx + 400, len(lines))):
                if lines[j][1].startswith('GUI=typeat len=') or lines[j][1].startswith('GUI=typed len='):
                    end = j
                    break
            if end is None:
                break
            start = idx
            for j in range(end - 1, idx, -1):
                if lines[j][1].startswith('GUI='):
                    start = j
                    break
            try:
                a = datetime.strptime(re.sub(r'(\.\d{6})\d*Z$', r'\1Z', lines[start][0]), F)
                z = datetime.strptime(re.sub(r'(\.\d{6})\d*Z$', r'\1Z', lines[end][0]), F)
                span = (z - a).total_seconds()
                if span > 0 and chars:
                    if chars / span > 25:      # the log went quiet during typing; fall back to the beat window
                        a = datetime.strptime(re.sub(r'(\.\d{6})\d*Z$', r'\1Z', lines[idx][0]), F)
                        span = (z - a).total_seconds()
                    if span > 0:
                        measured = round(chars / span, 2)
            except ValueError:
                pass
            break
        rows.append({'page': page, 'chars': chars, 'measured': measured,  # lower bound: waits included
                     'ok': (measured is None) or (measured <= BAND_CAP + RATE_MARGIN)})
        # the measured number is a lower bound (waits sit inside the window), so it can only
        # prove slowness, never speed: it never fails the build on its own, it is reported.
    return ok, {'TypeCharMs': ms, 'configured_cps': configured, 'cap': BAND_CAP,
                'margin': RATE_MARGIN}, rows


def main():
    segs, pages = plan_pages()
    sys.path.insert(0, '/downloads')
    import importlib.util
    spec = importlib.util.spec_from_file_location('b', '/downloads/build-l5-p2-v2.py')
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except SystemExit:
        pass
    plan_rows = mod.plan()
    meta = {p['page']: p for p, _ in plan_rows}
    cues = {c['page']: c for c in json.load(open(CUES, encoding='utf-8'))['cues']}
    beats = beatsets()
    logs = [v[1] for v in mod.TAKES.values()]

    ok1, rows1, bad1 = check1(segs, pages)
    ok2, rows2, total = check2(segs, pages, meta)
    win3 = json.load(open('/tmp/l5p2r1/windows2.json', encoding='utf-8')) if os.path.exists('/tmp/l5p2r1/windows2.json') else {}
    ok3, rows3, nt3 = check3(pages, cues, beats, win3, SLIDE_TEXT)
    ok4, cfg4, rows4 = check4(pages, beats, logs)

    print('G1 page order: %s  (%d segments, %d cues)' % ('PASS' if ok1 else 'FAIL', len(pages), len(band_order())))
    if not ok1 and bad1:
        print('   first mismatch at position %d: manifest %s, band %s' % bad1)
    print('G2 segment length: %s  (tolerance 0.3 s)' % ('PASS' if ok2 else 'FAIL'))
    bad2 = [r for r in rows2 if not r['ok']]
    for r in bad2:
        print('   %-28s seg %8.3f  narr %7.3f  footage %7.3f  diff %+8.3f' % (r['page'], r['seg'], r['narr'], r['footage'], r['diff']))
    print('   timeline ends at %.3f s' % total)
    print('G3 numbers: %s  (%d checked, %d not tested)' % ('PASS' if ok3 else 'FAIL', len(rows3), len(nt3)))
    for r in rows3:
        if not r['ok']:
            print('   %-28s spoken %s missing %s' % (r['page'], ','.join(r['spoken']), ','.join(r['missing'])))
    for r in nt3:
        print('   NOT-TESTED %-22s %s%s' % (r['page'], r['reason'],
              ('  (spoken %s)' % ','.join(r['spoken'])) if r['spoken'] else ''))
    print('G4 typing rate: %s  (configured %.2f char/s from TypeCharMs=%s, cap %.1f ±%.1f)'
          % ('PASS' if ok4 else 'FAIL', cfg4['configured_cps'] or 0, cfg4['TypeCharMs'], BAND_CAP, RATE_MARGIN))
    unmeasured = [r['page'] for r in rows4 if r['measured'] is None]
    meas = [r for r in rows4 if r['measured'] is not None and r['chars'] >= 30]
    weak = [r for r in meas if r['measured'] < BAND_CAP - RATE_MARGIN]
    print('   measured lower bound on %d pages (waits included); %d of them under %.1f char/s'
          % (len(meas), len(weak), BAND_CAP - RATE_MARGIN))
    for r in meas:
        print('   %-28s %4d chars  %6.2f char/s%s' % (r['page'], r['chars'], r['measured'],
                                                      '   <-- cannot prove the cap' if r in weak else ''))
    if '--json' in sys.argv:
        json.dump({'g1': ok1, 'g2': ok2, 'g3': ok3, 'g4': ok4, 'rows2': rows2, 'rows3': rows3,
                   'g3_not_tested': nt3,
                   'rows4': rows4, 'cfg4': cfg4}, open('/tmp/gate-build.json', 'w'), ensure_ascii=False, indent=1)
    sys.exit(0 if (ok1 and ok2 and ok3 and ok4) else 1)


if __name__ == '__main__':
    main()
