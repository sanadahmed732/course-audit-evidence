| beat | starts at (s) | steps |
|---|---|---|
| L4-I19 | 3.812 | type A cd /c/course/04/orders-report 26 ; clear A ; type A git switch -c count-units 26 ; hold 200 ; code focus ; code key ^p ; code waitms 300 ; code type scripts/report.py ; code key {ENTER} ; code waitms 400 ; code key ^g ; code type 7 ; code key {ENTER} ; code waitms 200 ; code key {END}^+{LEFT} ; code type True ; code key ^s ; focus A ; type A python scripts/report.py 26 ; hold 400 ; type A git add scripts/report.py 26 ; type A git commit -m "Show total units" 26 ; hold 600 ; pad |
