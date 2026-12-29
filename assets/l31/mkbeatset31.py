# Builds BEATSET-L31.json (part one) for the capture harness.
# Page order in the beatset = recording order. Page 01 is recorded LAST.
# The commands and the editor lines come from the kit's own run log (STEPS.json) and from
# model-answers.md, so nothing here is invented.
import json, subprocess, os, sys

A = 'assets/l31'
REPO = '/d/a/course-audit-evidence/course-audit-evidence'
T = 45
W = ['termfocus', 'wait:500']
AUDIO = '/workspace/l31/audio'


def dur(cue):
    # the kit names its clips 31-pNN-c1.wav, so cue 3 is 31-p03-c1.wav
    name = '31-p%s-c1.wav' % str(cue).zfill(2)
    p = os.path.join(AUDIO, name)
    if not os.path.exists(p):
        return 15.0
    return round(float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                       '-of', 'csv=p=0', p], capture_output=True, text=True).stdout), 2)


PRESTAGE = ["bash %s/assets/l31/prestage.sh" % REPO]

CONFIG = '''
    "database": "design",
    "source": "shop",
    "target": "report",
    "start_from": "2026-01-01",
    "days_a_step": 30
}'''

LOADS = '''
branches,full,,3 lines and no date
offers,full,,the app deletes offers and there is no date
orders,incremental,written_at,43114 lines and only 146 new ones a day'''

DESIGN = '''
- source: shop.branches, shop.offers and shop.orders
- target: the same three names in report
- runs: every night at 23:45, after the data of 22:00
- extract: copies the new lines as they are
- transform: the rules of map.csv, and nothing else
- load: writes the rows, and counts them
- patterns: loads.csv says full or incremental for each table
- config: config.json, and the password stays in pg.env'''

REFUND_LINE = 'drivers,full,,only 60 lines and the app deletes some of them'


def beat(bid, page, cue, lines=None, gui=None, expect='', expectLines=None, pad=None, declares=None):
    b = {'id': bid, 'page': page, 'cue': cue,
         'gui': gui if gui is not None else list(W),
         'lines': lines or [], 'setup': [], 'verify': '', 'expect': expect,
         'expectLines': expectLines or [], 'linesAfter': 0,
         'pad': pad if pad is not None else dur(cue),
         'fixtures': {}, 'afterSha': {}, 'typeMs': T}
    if declares:
        b['declares'] = declares
    return b


beats = []

# cue 3 - make the project (the whole package comes out of start_design.py)
beats.append(beat('P03_MAKE', '03_make_project', 3,
    lines=['mkdir 31',
           'mv start_design.py check_design.py 31/',
           'cd 31',
           'python start_design.py',
           'cd shop-design',
           'code -r .',
           'git init -b main',
           'source ../../17/shop-db/pg.env',
           'psql -c "CREATE DATABASE design"',
           'psql -d design -f tables.sql',
           'ls'],
    expectLines=['Made  : shop-design', 'CREATE DATABASE', 'ready'],
    declares=['C:/course/31/shop-design/tables.sql', 'C:/course/31/shop-design/facts.sql',
              'C:/course/31/shop-design/oneshot.sql', 'C:/course/31/shop-design/steps.sql',
              'C:/course/31/shop-design/config.json', 'C:/course/31/shop-design/loads.csv',
              'C:/course/31/shop-design/design.md', 'C:/course/31/shop-design/map.csv',
              'C:/course/31/shop-design/plan.py', 'C:/course/31/shop-design/run.py',
              'C:/course/31/shop-design/extract.sql', 'C:/course/31/shop-design/transform.sql',
              'C:/course/31/shop-design/load_new.sql', 'C:/course/31/shop-design/load_full.sql',
              'C:/course/31/shop-design/same.sql', 'C:/course/31/shop-design/clock.sql',
              'C:/course/31/shop-design/columns.sql', 'C:/course/31/shop-design/TASK.md']))

# cue 5 - everything in one file
beats.append(beat('P05_ONESHOT', '05_all_in_one', 5,
    lines=['psql -d design -f oneshot.sql'],
    expectLines=['report']))

# cue 6 - count each step
beats.append(beat('P06_STEPS', '06_count_each', 6,
    lines=['psql -d design -f steps.sql'],
    expectLines=['report']))

# cue 8 - write config.json
beats.append(beat('P08_CONFIG', '08_write_config', 8,
    gui=['wait:600', 'open:config.json', 'wait:1200', 'key:^{END}', 'wait:200',
         'typeat:' + CONFIG, 'wait:500', 'key:^s', 'wait:1000', 'termfocus', 'wait:400'],
    lines=['python plan.py loads.csv'],
    expectLines=['nights']))

# cue 10 - ask a table
beats.append(beat('P10_FACTS', '10_ask_table', 10,
    lines=['psql -d design -f facts.sql'],
    expectLines=['report']))

# cue 12 - write loads.csv
beats.append(beat('P12_LOADS', '12_write_loads', 12,
    gui=['wait:600', 'open:loads.csv', 'wait:1200', 'key:^{END}', 'wait:200',
         'typeat:' + LOADS, 'wait:500', 'key:^s', 'wait:1000', 'termfocus', 'wait:400'],
    lines=['python plan.py loads.csv'],
    expectLines=['nights']))

# cue 13 - write design.md, then the first commit
beats.append(beat('P13_DESIGN', '13_write_design', 13,
    gui=['wait:600', 'open:design.md', 'wait:1200', 'key:^{END}', 'wait:200',
         'typeat:' + DESIGN, 'wait:500', 'key:^s', 'wait:1000', 'termfocus', 'wait:400'],
    lines=['git add .', 'git commit -m "Write the first half of the design"'],
    expectLines=['files changed']))

# cue 15 - the date is not enough: check, fix refundloads.csv, commit, check again
beats.append(beat('P15_CHECK', '15_date_not_enough', 15,
    lines=['python ../check_design.py --part 1'],
    expect='NOT READY',
    expectLines=['drivers']))
beats.append(beat('P15_FIX', '15_date_not_enough', 15,
    gui=['wait:600', 'open:refundloads.csv', 'wait:1200', 'key:^{HOME}', 'wait:200',
         'key:{DOWN}', 'wait:80', 'key:{DOWN}', 'wait:80', 'key:{END}', 'wait:200',
         'key:+{HOME}', 'wait:200', 'typeat:' + REFUND_LINE, 'wait:400', 'key:^s', 'wait:1000',
         'termfocus', 'wait:400'],
    lines=['git add .', 'git commit -m "Load all the drivers every night"',
           'python ../check_design.py --part 1'],
    expect='READY',
    expectLines=['OK', 'READY']))

# cue 1 - recorded last: one page, the whole picture
beats.append(beat('P01_WHOLE', '01_one_page', 1,
    lines=['source ../../17/shop-db/pg.env', 'cat design.md', 'python plan.py loads.csv'],
    expectLines=['Design:', 'nights']))

out = {'lecture': 31, 'session': 'l31-p1', 'cwd': '/c/course', 'warm': 'C:/course',
       'prestage': PRESTAGE, 'beats': beats, 'declares': {}}
json.dump(out, open('out/BEATSET-L31.json', 'w'), indent=1, ensure_ascii=False)
print('beats', len(beats), 'pages', sorted({b['page'] for b in beats}))
