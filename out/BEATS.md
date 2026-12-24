| beat | starts at (s) | lines |
|---|---|---|
| L1-RT1 | 7.058 | cd /c/ @400 |
| L1-RT2 | 14.583 | rm -rf /c/course @600 ; mkdir -p /c/course @400 ; mkdir -p /c/course/01-foundations @400 ; printf 'print("hello from a python file")\n' > /c/course/01-foundations/hello.py @400 |
| L1-PREP | 34.242 | cd /c/course @300 ; mkdir -p 01/data 01/scripts 01/logs @400 ; printf 'import sys, shutil, os\nok = True\nv = str(sys.version_info[0]) + \".\" + str(sys.version_info[1])\nprint(\"python\", v)\nfor p in (\"git\", \"code\", \"py\"):\n    have = bool(shutil.which(p))\n    print(p, \"ok\" if have else \"missing\")\n    ok = ok and have\nfor d in (\"data\", \"scripts\", \"logs\"):\n    have = os.path.isdir(d)\n    print(d, \"ok\" if have else \"missing\")\n    ok = ok and have\nprint(\"READY\" if ok else \"NOT READY\")\n' > /c/course/01/scripts/check_environment.py @1500 |
| L1-19 | 64.959 | code -n C:/course/01 @16000 |
| L1-34 | 88.383 | python /c/course/01/scripts/check_environment.py @18000 |
