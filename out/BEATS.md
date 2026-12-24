| beat | starts at (s) | lines |
|---|---|---|
| L1-RT1 | 7.07 | cd /c/ @400 |
| L1-RT2 | 14.621 | rm -rf /c/course @600 ; mkdir -p /c/course @400 ; mkdir -p /c/course/01-foundations @400 ; printf 'print("hello from a python file")\n' > /c/course/01-foundations/hello.py @400 |
| L1-10 | 34.217 | cd /c/ @300 ; mkdir -p course @400 ; mkdir course/01 @400 ; mkdir course/01/data course/01/scripts course/01/logs @600 ; ls course/01 @16000 |
| L1-13 | 70.229 | git --version @17000 |
| L1-15 | 94.398 | cd /c/course/01 @400 ; pwd @17000 |
| L1-16 | 121.307 | ls @22000 |
| L1-18 | 150.151 | code --version @17000 |
| L1-19 | 174.365 | code . @15000 |
| L1-22 | 196.346 | py --version @18000 |
| L1-23 | 221.567 | python --version @19000 |
| L1-24 | 247.858 | cd /c/course/01 @300 ; printf 'print("Hello from my first file")\n' > scripts/first_file.py @800 ; cat scripts/first_file.py @17000 |
| L1-25 | 280.328 | python scripts/first_file.py @20000 |
| L1-STAGE | 307.991 | cd /c/course/01 @300 ; printf 'order_id,amount\nORD-01,13\nORD-02,9\nORD-03,12\nORD-04,15\nORD-05,8\nORD-06,11\nORD-07,10\nORD-01,13\n' > data/orders.csv @800 ; printf 'import csv\nrows = list(csv.DictReader(open(\"data/orders.csv\")))\nprint(\"rows\", len(rows))\ntotal = sum(float(r[\"amount\"]) for r in rows)\nprint(\"total\", int(total))\nseen = set()\nuniq = 0\nfor r in rows:\n    if r[\"order_id\"] in seen:\n        print(\"duplicate\", r[\"order_id\"], int(float(r[\"amount\"])))\n        continue\n    seen.add(r[\"order_id\"])\n    uniq += float(r[\"amount\"])\nprint(\"unique total\", int(uniq))\n' > scripts/check_orders.py @1500 ; printf 'import sys, shutil, os\nok = True\nprint(\"python\", \"%%d.%%d\" % sys.version_info[:2])\nfor p in (\"git\", \"code\", \"py\"):\n    have = bool(shutil.which(p))\n    print(p, \"ok\" if have else \"missing\")\n    ok = ok and have\nfor d in (\"data\", \"scripts\", \"logs\"):\n    have = os.path.isdir(d)\n    print(d, \"ok\" if have else \"missing\")\n    ok = ok and have\nprint(\"READY\" if ok else \"NOT READY\")\n' > scripts/check_environment.py @1500 ; printf 'run 2026-12-15 22:01 ok\n' > logs/run.log @400 ; python scripts/check_orders.py @2500 |
| L1-27 | 368.559 | python scripts/check_orders.py @17000 |
| L1-28 | 393.295 | ls logs @800 ; cat logs/run.log @16000 |
| L1-31 | 419.74 | cd .. @400 ; python scripts/first_file.py @1800 ; cd 01 @400 ; python scripts/first_file.py @18000 |
| L1-34 | 455.48 | python scripts/check_environment.py @18000 |
