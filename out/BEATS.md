| beat | starts at (s) | steps |
|---|---|---|
| L4-G08 | 3.839 | type A cd /c/course/04/orders-report 26 ; clear A ; type A code . 26 ; hold 1200 ; code focus ; code newfile ; code type .env
logs/ ; code save C:\course\04\orders-report\.gitignore 1800 500 1500 ; focus A ; type A git status 26 ; hold 4000 ; pad |
| L4-GST1 | 23.4 | type A git add . 26 ; type A git commit -m "Add daily orders report" 26 ; type A sed -i 's/ONLY_PAID = False/ONLY_PAID = True/' scripts/report.py 26 ; type A git add scripts/report.py 26 ; type A git commit -m "Count paid orders only" 26 ; hold 500 ; pad |
| L4-G19 | 32.066 | clear A ; type A git switch -c count-units 26 ; hold 600 ; code focus ; code key ^p ; code waitms 500 ; code type scripts/report.py ; code key {ENTER} ; code waitms 800 ; code key ^g ; code type 7 ; code key {ENTER} ; code waitms 400 ; code key {END}^+{LEFT} ; code type True ; code key ^s ; focus A ; type A python scripts/report.py 26 ; hold 1500 ; type A git add scripts/report.py 26 ; type A git commit -m "Show total units" 26 ; hold 2000 ; pad |
| L4-GST2 | 57.642 | type A git switch main 26 ; type A git merge --ff-only count-units 26 ; type A git switch -c show-biggest 26 ; type A sed -i 's/SHOW_BIGGEST = False/SHOW_BIGGEST = True/' scripts/report.py 26 ; type A git add scripts/report.py 26 ; type A git commit -m "Show the biggest order" 26 ; type A git switch main 26 ; hold 500 ; pad |
| L4-G27 | 68.771 | clear A ; type A git switch -c add-readme 26 ; hold 800 ; code focus ; code newfile ; code type # Orders report ; hold 600 ; code type 

Counts paid orders. The data is made up. ; hold 600 ; code save C:\course\04\orders-report\README.md 1800 500 1500 ; focus A ; type A git add README.md 26 ; type A git commit -m "Add README" 26 ; hold 1200 ; type A git status 26 ; hold 2000 ; pad |
