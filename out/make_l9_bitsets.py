"""Builds out/BEATSET-L9.json and out/BEATSET-L9P2.json from the lecture nine kit.

The kit's do/see strings are the source of truth; every typed line below is one kit step.
Editor work is one gui action per keystroke group so the harness can pace it; terminal work
stays in `lines`. afterSha carries the exact file each edit must leave behind.
"""
import hashlib
import json

REPO_ASSETS = 'assets/l9'
CO = '/d/a/course-audit-evidence/course-audit-evidence'
PY = '/c/Users/runneradmin/AppData/Local/Programs/Python/Python31411-Capture/python.exe'


def sha(text):
    return hashlib.sha256(text.replace('\r\n', '\n').encode('utf-8')).hexdigest()


def type_lines(lines):
    out = []
    for i, line in enumerate(lines):
        out += ['typeat:' + line, 'wait:250']
        if i != len(lines) - 1:
            out += ['key:{ENTER}']
    return out


def new_file(path, lines):
    return (['key:^n', 'wait:700', 'save:' + path, 'wait:1500']
            + type_lines(lines) + ['key:^s', 'wait:900', 'termfocus', 'wait:500'])


def goto(n):
    return ['key:^g', 'wait:400', 'typeat:%d' % n, 'wait:300', 'key:{ENTER}', 'wait:300',
            'key:{HOME}', 'wait:150']


def replace_line(n, text):
    return goto(n) + ['key:+{END}', 'wait:200', 'typeat:' + text, 'wait:300']


def insert_above(n, text):
    return goto(n) + ['key:{ENTER}', 'wait:200', 'typeat:' + text, 'wait:300']


def append_line(text):
    return ['key:^g', 'wait:400', 'typeat:999', 'wait:300', 'key:{ENTER}', 'wait:300',
            'key:{END}', 'wait:150', 'key:{ENTER}', 'wait:200', 'typeat:' + text, 'wait:300']


def save_close():
    return ['key:^s', 'wait:900', 'key:{HOME}', 'wait:150', 'termfocus', 'wait:500']


def beat(bid, page, gui, lines, expect=(), after=None, setup=None):
    b = {'id': bid, 'page': page, 'gui': gui, 'lines': lines, 'expect': '',
         'expectLines': list(expect), 'pad': 0, 'fixtures': {}, 'afterSha': {}}
    if after:
        for path, text in after.items():
            b['afterSha'][path] = sha(text)
    if setup:
        b['setup'] = setup
    return b


def write(path, data):
    with open(path, 'w', encoding='utf-8') as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
        handle.write('\n')
    print('wrote', path, 'beats', len(data['beats']))


# ---------------------------------------------------------------- texts the pages leave behind
DATES = '\n'.join(['from datetime import datetime', 'def read_day(text):',
                   '    return datetime.strptime(text, "%d/%m/%Y")',
                   'print(read_day("45/12/2026"))'])

TRY_IT = '\n'.join(['for text in ["3", "two", "4"]:', '    try:', '        print(int(text))',
                    '    except ValueError:', '        print("Not a number :", text)'])
TRY_IT_TXT = TRY_IT.replace('print(int(text))', 'print(int(txt))')
TRY_IT_BROAD = TRY_IT_TXT.replace('except ValueError:', 'except Exception:')
TRY_IT_NAMED = TRY_IT.replace('except ValueError:', 'except Exception:')

OPEN_DAY_CVS = '\n'.join(['from pathlib import Path', 'try:',
                          '    text = Path("data/orders.cvs").read_text(encoding="utf-8")',
                          'except FileNotFoundError as error:',
                          '    print("No file :", error.filename)'])
OPEN_DAY_DOORS = '\n'.join([OPEN_DAY_CVS, 'else:',
                            '    print("Lines :", len(text.splitlines()))', 'finally:',
                            '    print("Done")'])
OPEN_DAY_FIXED = OPEN_DAY_DOORS.replace('data/orders.cvs', 'data/orders.csv')

QUANTITY = '\n'.join(['def read_quantity(text):', '    quantity = int(text)',
                      '    if quantity < 1:',
                      '        raise ValueError(f"quantity must be 1 or more, not {quantity}")',
                      '    return quantity', 'print(read_quantity("3"))',
                      'print(read_quantity("0"))'])

UNITS = '\n'.join(['import csv', 'from pathlib import Path', 'def read_rows():',
                   '    with Path("data/orders.csv").open(encoding="utf-8", newline="") as file:',
                   '        return list(csv.DictReader(file))', 'def get_quantity(row):',
                   '    return int(row["quantity"])', 'def add_up(rows):', '    total = 0',
                   '    for row in rows:', '        total += get_quantity(row)',
                   '    return total', 'print("Units :", add_up(read_rows()))'])

SAFE_7 = UNITS.replace('    return int(row["quantity"])', '    quantity = int(row["quantity"])')
SAFE_8 = SAFE_7.replace('def add_up(rows):',
                        '    if quantity < 1:\n        raise ValueError(f"quantity must be 1 or more, not {quantity}")\n    return quantity\ndef add_up(rows):')
SAFE_TRY = SAFE_8.replace('        total += get_quantity(row)', '        try:')
SAFE_15 = SAFE_TRY.replace('    return total',
                           '            total += get_quantity(row)\n        except ValueError as error:\n            print("Skipped", row["order"], ":", error)\n    return total')
SAFE = SAFE_15

TOTAL_BUG = '\n'.join(['quantities = [3, 4, 2]', 'total = 0', 'for quantity in quantities:',
                       '    total = quantity', 'print("Total :", total)'])
TOTAL_BREAK = '\n'.join(['quantities = [3, 4, 2]', 'total = 0', 'for quantity in quantities:',
                         '    total = quantity', '    breakpoint()', 'print("Total :", total)'])
TOTAL_FIXED = TOTAL_BUG.replace('    total = quantity', '    total += quantity')

PRICES = open(REPO_ASSETS + '/prices.py').read().rstrip('\n')
PRICES_FIXED = PRICES.replace('        except Exception:', '        except ValueError:')

LOG_IT = '\n'.join(['import logging',
                    'logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")',
                    'logging.debug("Reading row by row")', 'logging.info("Loaded 2 orders")',
                    'logging.warning("Skipped order 2")'])
LOG_IT_FILE = LOG_IT.replace(
    'logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")',
    'logging.basicConfig(filename="practice.log", encoding="utf-8", level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")')

LOG_ERROR = '\n'.join(['import logging', 'try:', '    print(int("two"))', 'except ValueError:',
                       '    logging.exception("Order 2 is strange")', 'print("Still running")'])

SETTINGS_PY = '\n'.join(['import tomllib', 'from pathlib import Path',
                         'config = tomllib.loads(Path("config.toml").read_text(encoding="utf-8"))',
                         'print(config["orders_file"], config["max_quantity"])'])

ENV_PY = '\n'.join(['import os', 'print(os.environ.get("SHOP_NAME"))'])

NEED_TOKEN = '\n'.join(['import os', 'import sys', 'token = os.environ.get("SHOP_TOKEN")',
                        'if not token:', '    sys.exit("SHOP_TOKEN is not set")',
                        'print("Token : ready")'])

CONFIG = '# Settings of the order loader\norders_file = "data/orders.csv"\nlog_file = "loader.log"\nmax_quantity = 100\n'
CONFIG_50 = CONFIG.replace('max_quantity = 100', 'max_quantity = 50')
CONFIG_BROKEN = CONFIG_50.replace('orders_file = "data/orders.csv"', 'orders_file = data/orders.csv')

LOADER_CAMERA = open(REPO_ASSETS + '/state/load_orders_camera.py').read().rstrip('\n')
LOADER_FIXED = LOADER_CAMERA.replace('    logging.info(f"Token : {token}")', '    logging.info("Started")')
LOADER_READY = LOADER_FIXED.replace('        except Exception as error:', '        except ValueError as error:')

# ================================================================= part one
part1 = {
    'lecture': 9,
    'session': 'l9-capture',
    'cwd': '/c/course',
    'warm': 'C:/course/start_loader.py',
    'prestage': [
        'rm -rf /c/Users/runneradmin/.vscode/extensions/github.copilot-* /c/Users/runneradmin/.vscode/extensions/github.copilot-chat-*',
        'mkdir -p /c/Users/runneradmin/AppData/Roaming/Code/User',
        'cp ' + CO + '/assets/l9/settings.json /c/Users/runneradmin/AppData/Roaming/Code/User/settings.json',
        'mkdir -p /c/course',
        'cp ' + CO + '/assets/l9/start_loader.py /c/course/start_loader.py',
        'cp ' + CO + '/assets/l9/check_prices.py /c/course/check_prices.py',
        'ls /c/course',
    ],
    'beats': [],
    'declares': {'P02_MAKE_PROJECT': ['C:/course/09/order-loader/scripts/units.py',
                                      'C:/course/09/order-loader/data/orders.csv']},
}

part1['beats'] = [
    beat('P02_MAKE_PROJECT', '9-p02_make_project', ['termfocus'],
         ['cd /c/course', 'mkdir 09', 'cd 09', 'cp ../start_loader.py start_loader.py',
          'cp ../check_prices.py check_prices.py', 'python start_loader.py', 'cd order-loader', 'ls'],
         ['Made : order-loader', 'Data : made up, and the token is fake', 'README.md',
          'config.toml', 'data', 'load_orders.py', 'scripts']),
    beat('P03_IT_DIES', '9-p03_it_dies', ['termfocus'],
         ['cat scripts/units.py', 'python scripts/units.py'],
         ['ValueError: invalid literal for int() with base 10: \'two\'', 'line 13', 'line 11', 'line 7']),
    beat('P05A_CODE_DOT', '9-p05_not_your_file', ['termfocus'], ['code .']),
    beat('P05B_DATES', '9-p05_not_your_file', ['fitcode'] + new_file('scripts/dates.py', [
        'from datetime import datetime', 'def read_day(text):',
        '    return datetime.strptime(text, "%d/%m/%Y")', 'print(read_day("45/12/2026"))']),
        ['python scripts/dates.py'],
        ['ValueError: time data \'45/12/2026\' does not match format \'%d/%m/%Y\''],
        {'scripts/dates.py': DATES}),
    beat('P06_FIRST_TRY', '9-p06_first_try', new_file('scripts/try_it.py', TRY_IT.split('\n')),
         ['python scripts/try_it.py'], ['3', 'Not a number : two', '4'],
         {'scripts/try_it.py': TRY_IT}),
    beat('P08A_BROAD', '9-p08_hidden_typo',
         ['open:scripts/try_it.py', 'wait:900'] + replace_line(3, '        print(int(txt))')
         + replace_line(4, '    except Exception:') + save_close(),
         ['python scripts/try_it.py'],
         ['Not a number : 3', 'Not a number : two', 'Not a number : 4'],
         {'scripts/try_it.py': TRY_IT_BROAD}),
    beat('P08B_NAMED', '9-p08_hidden_typo', replace_line(4, '    except ValueError:') + save_close(),
         ['python scripts/try_it.py'],
         ['NameError: name \'txt\' is not defined. Did you mean: \'text\'?'],
         {'scripts/try_it.py': TRY_IT_TXT}),
    beat('P08C_RESTORE', '9-p08_hidden_typo', replace_line(3, '        print(int(text))') + save_close(),
         [], [], {'scripts/try_it.py': TRY_IT}),
    beat('P10_NOT_FOUND', '9-p10_not_found', new_file('scripts/open_day.py', OPEN_DAY_CVS.split('\n')),
         ['python scripts/open_day.py'], ['No file : data\\orders.cvs'],
         {'scripts/open_day.py': OPEN_DAY_CVS}),
    beat('P11A_DOORS', '9-p11_found_it',
         ['open:scripts/open_day.py', 'wait:900'] + append_line('else:')
         + append_line('    print("Lines :", len(text.splitlines()))')
         + append_line('finally:') + append_line('    print("Done")') + save_close(),
         ['python scripts/open_day.py'], ['No file : data\\orders.cvs', 'Done'],
         {'scripts/open_day.py': OPEN_DAY_DOORS}),
    beat('P11B_FIXNAME', '9-p11_found_it',
         replace_line(3, '    text = Path("data/orders.csv").read_text(encoding="utf-8")') + save_close(),
         ['python scripts/open_day.py'], ['Lines : 6', 'Done'],
         {'scripts/open_day.py': OPEN_DAY_FIXED}),
    beat('P13_RAISE', '9-p13_raise_it', new_file('scripts/quantity.py', QUANTITY.split('\n')),
         ['python scripts/quantity.py'],
         ['3', 'ValueError: quantity must be 1 or more, not 0'],
         {'scripts/quantity.py': QUANTITY}),
    beat('P15A_COPY', '9-p15_safe_loop', ['termfocus'], ['cp scripts/units.py scripts/safe.py']),
    beat('P15B_SAFE', '9-p15_safe_loop',
         ['open:scripts/safe.py', 'wait:900']
         + replace_line(7, '    quantity = int(row["quantity"])')
         + insert_above(8, '    if quantity < 1:')
         + insert_above(9, '        raise ValueError(f"quantity must be 1 or more, not {quantity}")')
         + insert_above(10, '    return quantity')
         + replace_line(14, '        try:')
         + insert_above(15, '            total += get_quantity(row)')
         + insert_above(16, '        except ValueError as error:')
         + insert_above(17, '            print("Skipped", row["order"], ":", error)')
         + save_close(),
         ['python scripts/safe.py'],
         ['Skipped 2 : invalid literal for int() with base 10: \'two\'',
          'Skipped 3 : quantity must be 1 or more, not 0', 'Units : 507'],
         {'scripts/safe.py': SAFE}),
    beat('P16_TOTAL', '9-p16_wrong_total', new_file('scripts/total.py', TOTAL_BUG.split('\n')),
         ['python scripts/total.py'], ['Total : 2'], {'scripts/total.py': TOTAL_BUG}),
    beat('P17A_BREAK', '9-p17_stop_and_ask',
         ['open:scripts/total.py', 'wait:900'] + insert_above(5, '    breakpoint()') + save_close(),
         ['python scripts/total.py', 'p quantity, total', 'c', 'p quantity, total', 'c', 'c'],
         ['(3, 3)', '(4, 4)', 'Total : 2'], {'scripts/total.py': TOTAL_BREAK}),
    beat('P17B_FIX', '9-p17_stop_and_ask',
         goto(5) + ['key:^+{K}', 'wait:300']
         + replace_line(4, '    total += quantity') + save_close(),
         ['python scripts/total.py'], ['Total : 9'], {'scripts/total.py': TOTAL_FIXED}),
    beat('P21A_CHECK', '9-p21_check_prices', ['termfocus'],
         ['cat scripts/prices.py', 'python ../check_prices.py'],
         ['except Exception:', 'Called   : add_prices([\'10\', None])',
          'Expected : TypeError comes out', 'Found    : returned (10.0, 1)',
          'None is a bug in the program, not a bad price. You hid it', 'NOT READY: prices.py'],
         setup=['cp ' + CO + '/assets/l9/prices.py /c/course/09/order-loader/scripts/prices.py']),
    beat('P21B_NAMED', '9-p21_check_prices',
         ['open:scripts/prices.py', 'wait:900'] + replace_line(12, '        except ValueError:') + save_close(),
         ['python ../check_prices.py'], ['OK       prices.py', 'READY'],
         {'scripts/prices.py': PRICES_FIXED}),
    beat('P01_OPEN_SAFE', '9-p01_open_safe', ['termfocus'],
         ['cat data/orders.csv', 'python scripts/safe.py'],
         ['1,Rice 5 kg,3', '5,Pasta 400 g,500', 'Units : 507']),
]

write('/workspace/repo/out/BEATSET-L9.json', part1)

# ================================================================= part two
part2 = {
    'lecture': 9,
    'session': 'l9p2-capture',
    'cwd': '/c/course/09/order-loader',
    'warm': 'C:/course/09/order-loader/load_orders.py',
    'prestage': [
        'rm -rf /c/Users/runneradmin/.vscode/extensions/github.copilot-* /c/Users/runneradmin/.vscode/extensions/github.copilot-chat-*',
        'mkdir -p /c/Users/runneradmin/AppData/Roaming/Code/User',
        'cp ' + CO + '/assets/l9/settings.json /c/Users/runneradmin/AppData/Roaming/Code/User/settings.json',
        'mkdir -p /c/course/09',
        'cp ' + CO + '/assets/l9/start_loader.py /c/course/09/start_loader.py',
        'cp ' + CO + '/assets/l9/check_prices.py /c/course/09/check_prices.py',
        'cp ' + CO + '/assets/l9/check_loader.py /c/course/09/check_loader.py',
        'cp ' + CO + '/assets/l9/camera_loader.py /c/course/09/camera_loader.py',
        'cp ' + CO + '/assets/l9/loader_body.py /c/course/09/loader_body.py',
        'cd /c/course/09 && ' + PY + ' start_loader.py',
        'touch /c/course/09/order-loader/load_orders.py /c/course/09/order-loader/config.toml',
        'cp ' + CO + '/assets/l9/state/dates.py /c/course/09/order-loader/scripts/dates.py',
        'cp ' + CO + '/assets/l9/state/try_it.py /c/course/09/order-loader/scripts/try_it.py',
        'cp ' + CO + '/assets/l9/state/open_day.py /c/course/09/order-loader/scripts/open_day.py',
        'cp ' + CO + '/assets/l9/state/quantity.py /c/course/09/order-loader/scripts/quantity.py',
        'cp ' + CO + '/assets/l9/state/safe.py /c/course/09/order-loader/scripts/safe.py',
        'cp ' + CO + '/assets/l9/state/total.py /c/course/09/order-loader/scripts/total.py',
        'cp ' + CO + '/assets/l9/prices.py /c/course/09/order-loader/scripts/prices.py',
        'ls /c/course/09/order-loader/scripts',
    ],
    'beats': [],
}

part2['beats'] = [
    beat('P02_LOG_IT', '9-p02_first_log', new_file('scripts/log_it.py', LOG_IT.split('\n')),
         ['python scripts/log_it.py'], ['INFO Loaded 2 orders', 'WARNING Skipped order 2'],
         {'scripts/log_it.py': LOG_IT}),
    beat('P04_LOG_FILE', '9-p04_log_file',
         ['open:scripts/log_it.py', 'wait:900'] + replace_line(2, LOG_IT_FILE.split('\n')[1]) + save_close(),
         ['python scripts/log_it.py', 'python scripts/log_it.py', 'cat practice.log'],
         ['WARNING Skipped order 2'], {'scripts/log_it.py': LOG_IT_FILE}),
    beat('P06_LOG_ERROR', '9-p06_log_traceback', new_file('scripts/log_error.py', LOG_ERROR.split('\n')),
         ['python scripts/log_error.py'],
         ['ERROR:root:Order 2 is strange',
          "ValueError: invalid literal for int() with base 10: 'two'", 'Still running'],
         {'scripts/log_error.py': LOG_ERROR}),
    beat('P07A_SHOW_CONFIG', '9-p07_config_file', ['termfocus'], ['cat config.toml'],
         ['orders_file = "data/orders.csv"', 'log_file = "loader.log"', 'max_quantity = 100']),
    beat('P07B_SETTINGS', '9-p07_config_file', new_file('scripts/settings.py', SETTINGS_PY.split('\n')),
         ['python scripts/settings.py'], ['data/orders.csv 100'],
         {'scripts/settings.py': SETTINGS_PY}),
    beat('P07C_LIMIT', '9-p07_config_file',
         ['open:config.toml', 'wait:900'] + replace_line(4, 'max_quantity = 50') + save_close(),
         ['python scripts/settings.py'], ['data/orders.csv 50'], {'config.toml': CONFIG_50}),
    beat('P09A_BROKEN', '9-p09_broken_config',
         replace_line(2, 'orders_file = data/orders.csv') + save_close(),
         ['python scripts/settings.py'],
         ['tomllib.TOMLDecodeError: Invalid value (at line 2, column 15)'],
         {'config.toml': CONFIG_BROKEN}),
    beat('P09B_RESTORE', '9-p09_broken_config',
         replace_line(2, 'orders_file = "data/orders.csv"')
         + replace_line(4, 'max_quantity = 100') + save_close(),
         ['python scripts/settings.py'], ['data/orders.csv 100'], {'config.toml': CONFIG}),
    beat('P10_ENV', '9-p10_environment', new_file('scripts/env.py', ENV_PY.split('\n')),
         ['python scripts/env.py', 'export SHOP_NAME=Corner', 'python scripts/env.py',
          'SHOP_NAME=Market python scripts/env.py', 'python scripts/env.py'],
         ['None', 'Corner', 'Market', 'Corner'], {'scripts/env.py': ENV_PY}),
    beat('P12_SECRET', '9-p12_secret_in_code', ['termfocus'], ['grep -n TOKEN load_orders.py'],
         ['6:TOKEN = "fake-token-not-real"  # for the shop service']),
    beat('P14_NEED_TOKEN', '9-p14_need_token', new_file('scripts/need_token.py', NEED_TOKEN.split('\n')),
         ['python scripts/need_token.py', 'echo $?'],
         ['SHOP_TOKEN is not set', '1'], {'scripts/need_token.py': NEED_TOKEN}),
    beat('P15_TOKEN_HIDDEN', '9-p15_token_hidden', ['termfocus'],
         ['read -rs SHOP_TOKEN', 'fake-token-not-real', 'export SHOP_TOKEN',
          'python scripts/need_token.py'],
         ['Token : ready']),
    beat('P18_OLD_PROGRAM', '9-p18_old_program', ['termfocus'],
         ['python load_orders.py', 'cat README.md'],
         ["ValueError: invalid literal for int() with base 10: 'two'",
          'INFO Loaded 2, skipped 3']),
    beat('P21A_CHECK_LOADER', '9-p21_check_loader', ['termfocus'], ['python ../check_loader.py'],
         ['OK       good orders', 'OK       bad orders', 'WRONG    strange error',
          'WRONG    the secret', 'NOT READY: strange error, the secret'],
         setup=[PY + ' /c/course/09/camera_loader.py']),
    beat('P21B_SECRET_FIX', '9-p21_check_loader',
         ['open:load_orders.py', 'wait:900'] + replace_line(42, '    logging.info("Started")') + save_close(),
         ['python ../check_loader.py'], ['OK       the secret'],
         {'load_orders.py': LOADER_FIXED}),
    beat('P22A_STRANGE', '9-p22_check_ready', ['termfocus'], ['python ../check_loader.py'],
         ['WRONG    strange error', 'The quantity column is gone. That is not a bad order',
          'Expected : KeyError comes out', 'Found    : exit code 0, and the error was hidden']),
    beat('P22B_NAMED', '9-p22_check_ready',
         ['open:load_orders.py', 'wait:900']
         + replace_line(28, '        except ValueError as error:') + save_close(),
         ['python ../check_loader.py'],
         ['OK       strange error', 'OK       the secret', 'READY'],
         {'load_orders.py': LOADER_READY}),
    beat('P01_FINAL_RUN', '9-p01_open_loader', ['termfocus'],
         ['python load_orders.py', 'cat loader.log', 'cat out/loaded.jsonl'],
         ['WARNING Order 2 skipped: invalid literal for int() with base 10: \'two\'',
          'WARNING Order 3 skipped: quantity must be 1 to 100, not 0',
          'WARNING Order 5 skipped: quantity must be 1 to 100, not 500',
          'INFO Loaded 2, skipped 3', '"quantity": 3', '"quantity": 4']),
]

write('/workspace/repo/out/BEATSET-L9P2.json', part2)
print('LOADER_READY lines 28/42:', LOADER_READY.split('\n')[27], '|', LOADER_READY.split('\n')[41])
print('SAFE matches asset:', SAFE == open(REPO_ASSETS + '/state/safe.py').read().rstrip('\n'))
print('TOTAL_FIXED matches asset:', TOTAL_FIXED == open(REPO_ASSETS + '/state/total.py').read().rstrip('\n'))
print('OPEN_DAY_FIXED matches asset:', OPEN_DAY_FIXED == open(REPO_ASSETS + '/state/open_day.py').read().rstrip('\n'))
