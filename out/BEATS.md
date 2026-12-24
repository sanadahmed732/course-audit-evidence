| beat | starts at (s) | lines |
|---|---|---|
| L1-RT1 | 7.123 | cd /c/ @400 |
| L1-RT2 | 14.682 | rm -rf /c/course @600 ; mkdir -p /c/course @400 ; mkdir -p /c/course/01-foundations @400 ; printf 'print("hello from a python file")\n' > /c/course/01-foundations/hello.py @400 |
| L1-10 | 34.477 | cd /c/ @300 ; mkdir -p course @400 ; mkdir course/01 @400 ; mkdir course/01/data course/01/scripts course/01/logs @600 ; ls course/01 @1800 |
| L1-13 | 56.409 | git --version @1500 |
| L1-15 | 65.093 | cd /c/course/01 @400 ; pwd @1500 |
| L1-16 | 76.453 | ls @1800 |
| L1-18 | 85.169 | code --version @1800 |
| L1-19 | 94.228 | code . @2500 |
| L1-22 | 104.373 | py --version @1500 |
| L1-23 | 113.738 | python --version @1500 |
| L1-24 | 122.575 | cd /c/course/01 @300 ; printf 'print("Hello from my first file")\n' > scripts/first_file.py @800 ; cat scripts/first_file.py @1800 |
| L1-25 | 140.02 | python scripts/first_file.py @1800 |
| L1-STAGE | 149.542 | cd /c/course/01 @300 ; printf 'order_id,amount\nORD-01,13\nORD-02,9\nORD-03,12\nORD-04,15\nORD-05,8\nORD-06,11\nORD-07,10\nORD-01,13\n' > data/orders.csv @800 ; printf 'import csv\nrows = list(csv.DictReader(open(\"data/orders.csv\")))\nprint(\"rows\", len(rows))\ntotal = sum(float(r[\"amount\"]) for r in rows)\nprint(\"total\", int(total))\nseen = set()\nuniq = 0\nfor r in rows:\n    if r[\"order_id\"] in seen:\n        print(\"duplicate\", r[\"order_id\"], int(float(r[\"amount\"])))\n        continue\n    seen.add(r[\"order_id\"])\n    uniq += float(r[\"amount\"])\nprint(\"unique total\", int(uniq))\n' > scripts/check_orders.py @1500 ; printf 'import sys, shutil, os\nok = True\nprint(\"python\", \"%%d.%%d\" % sys.version_info[:2])\nfor p in (\"git\", \"code\", \"py\"):\n    have = bool(shutil.which(p))\n    print(p, \"ok\" if have else \"missing\")\n    ok = ok and have\nfor d in (\"data\", \"scripts\", \"logs\"):\n    have = os.path.isdir(d)\n    print(d, \"ok\" if have else \"missing\")\n    ok = ok and have\nprint(\"READY\" if ok else \"NOT READY\")\n' > scripts/check_environment.py @1500 ; printf 'run 2026-12-15 22:01 ok\n' > logs/run.log @400 ; python scripts/check_orders.py @2500 |
| L1-27 | 210.395 | python scripts/check_orders.py @3000 |
| L1-28 | 221.151 | ls logs @800 ; cat logs/run.log @2000 |
| L1-31 | 233.58 | cd .. @400 ; python scripts/first_file.py @1800 ; cd 01 @400 ; python scripts/first_file.py @1800 |
| L1-34 | 253.157 | python scripts/check_environment.py @3000 |
