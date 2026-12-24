| beat | starts at (s) | steps |
|---|---|---|
| L4-H19 | 3.818 | type A cd /c/course/04/orders-report 26 ; clear A ; type A git switch -c count-units 26 ; hold 400 ; code focus ; code key ^p ; code waitms 400 ; code type scripts/report.py ; code key {ENTER} ; code waitms 600 ; code key ^g7{ENTER} ; code waitms 400 ; code key {END}^+{LEFT}True^s ; focus A ; type A python scripts/report.py 26 ; hold 900 ; type A git add scripts/report.py 26 ; type A git commit -m "Show total units" 26 ; hold 800 ; pad |
