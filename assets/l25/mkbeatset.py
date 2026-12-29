# Builds BEATSET-L25.json (part one) and BEATSET-L25P2.json (part two) for the capture harness.
# Page order in the beatset = recording order. Page 01 and 25-P01 are recorded LAST.
import json, subprocess, sys, os

A = 'assets/l25'
REPO = '/d/a/course-audit-evidence/course-audit-evidence'
T = 45          # typeMs (L21 house value)
W = ['termfocus', 'wait:500']

def dur(cue):
    p = 'audio/%s.wav' % cue
    return round(float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration',
                                       '-of','csv=p=0',p],capture_output=True,text=True).stdout), 2)

PRESTAGE = [
    "bash %s/assets/l25/pg-setup.sh" % REPO,
    "mkdir -p /c/Users/runneradmin/AppData/Roaming/Code/User",
    "cp %s/assets/l25/settings.json /c/Users/runneradmin/AppData/Roaming/Code/User/settings.json" % REPO,
    "mkdir -p /c/course/17/shop-db",
    "cp %s/assets/l25/pg.env /c/course/17/shop-db/pg.env" % REPO,
    "cp %s/assets/l25/start_model.py %s/assets/l25/check_model.py /c/course/" % (REPO, REPO),
    "mkdir -p /c/course/25",
    "cp %s/assets/l25/camera_model.py /c/course/25/camera_model.py" % REPO,
    "ls /c/course /c/course/17/shop-db /c/course/25",
]

def beat(bid, page, cue, lines=None, gui=None, expect='', expectLines=None, pad=None, declares=None):
    b = {
        'id': bid, 'page': page, 'cue': cue,
        'gui': gui if gui is not None else list(W),
        'lines': lines or [],
        'setup': [], 'verify': '', 'expect': expect,
        'expectLines': expectLines or [],
        'linesAfter': 0,
        'pad': pad if pad is not None else dur(cue),
        'fixtures': {}, 'afterSha': {}, 'typeMs': T,
    }
    if declares:
        b['declares'] = declares
    return b

# ---------------------------------------------------------------- part one
TABLES_SQL = """DROP SCHEMA IF EXISTS sales CASCADE;
CREATE SCHEMA sales;
CREATE TABLE sales.customers (
    customer_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    card text NOT NULL UNIQUE,
    name text NOT NULL,
    phone text NOT NULL
);
CREATE TABLE sales.orders (
    order_id integer PRIMARY KEY,
    customer_id integer NOT NULL REFERENCES sales.customers,
    ordered_on date NOT NULL
);"""

TABLES_ADD = """CREATE TABLE sales.products (
    product_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL UNIQUE,
    unit text NOT NULL
);
CREATE TABLE sales.lines (
    order_id integer REFERENCES sales.orders ON DELETE CASCADE,
    product_id integer REFERENCES sales.products,
    quantity integer NOT NULL CHECK (quantity > 0),
    price numeric(10,2) NOT NULL,
    PRIMARY KEY (order_id, product_id)
);"""

ERD_LINKS = """    customers ||--o{ orders : places
    orders ||--|{ lines : holds
    products ||--o{ lines : "is in\""""

ERD_LINES_BLOCK = """    lines {
        int order_id PK, FK
        int product_id PK, FK
        int quantity
        numeric price
    }"""

def part_one():
    beats = []

    # cue 3 - make the project
    beats.append(beat('P03_MAKE', '03_make_project', 3,
        lines=['cd /c/course', 'mkdir 25', 'cd 25',
               'cp ../start_model.py .', 'cp ../check_model.py .',
               'python start_model.py', 'cd shop-model',
               'source ../../17/shop-db/pg.env', 'ls'],
        expect='Made : shop-model',
        expectLines=['Made : shop-model', 'Data : made up', 'buying', 'erd.md', 'TASK.md'],
        declares=['C:/course/25/shop-model']))

    # cue 4 - the one sheet
    beats.append(beat('P04_SHEET', '04_one_sheet', 4,
        lines=['cat sheet.csv', 'grep C01 sheet.csv'],
        expectLines=['C01', '010-0001', '010-0009']))

    # cue 7 - the key that moves
    beats.append(beat('P07_KEY', '07_key_that_moves', 7,
        lines=['psql -c "CREATE DATABASE tanta"',
               'psql -d tanta -f by_phone.sql',
               'psql -d tanta -c "SELECT * FROM try.orders"',
               'psql -d tanta -c "UPDATE try.customers SET phone = \'010-0009\' WHERE phone = \'010-0001\'"'],
        expect='violates foreign key constraint',
        expectLines=['CREATE DATABASE', 'CREATE TABLE', '010-0001', 'violates foreign key constraint']))

    # cue 9 - two tables (editor: whole file typed, then run)
    beats.append(beat('P09_CODE', '09_two_tables', 9,
        gui=['termfocus', 'wait:500', 'wait:400'],
        lines=['code .']))
    beats.append(beat('P09_WRITE', '09_two_tables', 9,
        gui=['wait:900', 'newfile', 'wait:900', 'typeat:' + TABLES_SQL, 'wait:500',
             'save:tables.sql', 'wait:1200', 'termfocus', 'wait:500'],
        declares=['C:/course/25/shop-model/tables.sql']))
    beats.append(beat('P09_RUN', '09_two_tables', 9,
        lines=['psql -d tanta -f tables.sql',
               'psql -d tanta -c "INSERT INTO sales.customers (card, name, phone) VALUES (\'C01\', \'Mona\', \'010-0001\')"',
               'psql -d tanta -c "INSERT INTO sales.orders (order_id, customer_id, ordered_on) VALUES (1, 1, \'2026-12-01\')"',
               'psql -d tanta -c "UPDATE sales.customers SET phone = \'010-0009\' WHERE customer_id = 1"',
               'psql -d tanta -c "SELECT * FROM sales.orders"'],
        expectLines=['CREATE TABLE', 'INSERT 0 1', 'UPDATE 1']))

    # cue 10 - no owner
    beats.append(beat('P10_OWNER', '10_no_owner', 10,
        lines=['psql -d tanta -c "INSERT INTO sales.orders (order_id, customer_id, ordered_on) VALUES (2, 99, \'2026-12-03\')"',
               'psql -d tanta -c "DELETE FROM sales.customers WHERE customer_id = 1"'],
        expect='violates foreign key constraint',
        expectLines=['violates foreign key constraint', 'is not present in table', 'still referenced']))

    # cue 13 - the line between (append to tables.sql, then run)
    beats.append(beat('P13_WRITE', '13_line_between', 13,
        gui=['open:tables.sql', 'wait:1200', 'key:^{END}', 'wait:300', 'key:{ENTER}', 'wait:150',
             'typeat:' + TABLES_ADD, 'wait:500', 'key:^s', 'wait:1200', 'termfocus', 'wait:500']))
    beats.append(beat('P13_RUN', '13_line_between', 13,
        lines=['psql -d tanta -f tables.sql', 'psql -d tanta -f few.sql',
               'psql -d tanta -c "INSERT INTO sales.lines (order_id, product_id, quantity, price) VALUES (1, 1, 3, 30.00)"',
               'psql -d tanta -c "DELETE FROM sales.orders WHERE order_id = 1"',
               'psql -d tanta -c "SELECT count(*) FROM sales.lines"'],
        expectLines=['CREATE TABLE', 'violates unique constraint', 'DELETE 1']))

    # cue 16 - draw with words
    beats.append(beat('P16_DRAW', '16_draw_with_words', 16,
        lines=['python draw_erd.py', 'start erd.html'],
        expectLines=['tables', 'links']))
    beats.append(beat('P16_LINKS', '16_draw_with_words', 16,
        gui=['wait:600', 'open:erd.md', 'wait:1200', 'key:^{HOME}', 'wait:200',
             'key:{DOWN}', 'wait:80', 'key:{DOWN}', 'wait:80', 'key:{DOWN}', 'wait:80',
             'key:{END}', 'wait:200', 'key:{ENTER}', 'wait:200',
             'typeat:' + ERD_LINKS, 'wait:500', 'key:^{END}', 'wait:300',
             'key:{ENTER}', 'wait:150', 'typeat:' + ERD_LINES_BLOCK, 'wait:500',
             'key:^s', 'wait:1200', 'termfocus', 'wait:500']))
    beats.append(beat('P16_REDRAW', '16_draw_with_words', 16,
        lines=['python draw_erd.py', 'start erd.html'],
        expectLines=['4 tables', '3 links']))

    # cue 20 - one payment (check, fix, check, git)
    beats.append(beat('P20_CHECK', '20_one_payment', 20,
        lines=['python ../check_model.py --part 1'],
        expect='NOT READY',
        expectLines=['WRONG', 'NOT READY']))
    beats.append(beat('P20_FIX', '20_one_payment', 20,
        gui=['wait:600', 'open:erd.md', 'wait:1200', 'key:^{HOME}', 'wait:200',
             'key:{DOWN}', 'wait:80', 'key:{DOWN}', 'wait:80', 'key:{DOWN}', 'wait:80',
             'key:{DOWN}', 'wait:80', 'key:{DOWN}', 'wait:80', 'key:{DOWN}', 'wait:80',
             'key:{DOWN}', 'wait:80', 'key:{END}', 'wait:200', 'key:+{HOME}', 'wait:200',
             'typeat:    orders ||--o{ payments : "is paid by"', 'wait:400', 'key:^s', 'wait:800',
             'termfocus', 'wait:400']))
    beats.append(beat('P20_CHECK2', '20_one_payment', 20,
        lines=['python ../check_model.py --part 1'],
        expect='READY',
        expectLines=['OK', 'READY']))
    beats.append(beat('P20_GIT', '20_one_payment', 20,
        lines=['git init -b main', 'git add .', 'git commit -m "Answer part one"'],
        expectLines=['Initialized empty Git repository', 'files changed']))

    # cue 1 - the whole picture, recorded last
    beats.append(beat('P01_WHOLE', '01_the_whole_picture', 1,
        lines=['source ../../17/shop-db/pg.env', 'python draw_erd.py', 'start erd.html',
               'psql -d tanta -c "INSERT INTO sales.orders (order_id, customer_id, ordered_on) VALUES (50, 99, \'2026-12-23\')"'],
        expect='violates foreign key constraint',
        expectLines=['tables', 'links', 'violates foreign key constraint']))

    return {'lecture': 25, 'session': 'l25-p1', 'cwd': '/c/course', 'warm': 'C:/course',
            'prestage': PRESTAGE, 'beats': beats,
            'declares': {b['id']: b.get('declares', []) for b in beats if b.get('declares')}}

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'p1'
    d = part_one()
    out = 'out/BEATSET-L25.json' if which == 'p1' else 'out/BEATSET-L25P2.json'
    os.makedirs('out', exist_ok=True)
    json.dump(d, open(out, 'w'), ensure_ascii=False, indent=1)
    print(out, 'beats', len(d['beats']))
