| beat | starts at (s) | steps |
|---|---|---|
| L4-P03 | 3.992 | clear A ; type A cd /c/course 26 ; type A mkdir 04 26 ; type A cd 04 26 ; type A cp ~/Downloads/start_project.py ~/Downloads/check_repo.py . 26 ; type A ls 26 ; type A python start_project.py 26 ; type A cd orders-report 26 ; type A python scripts/report.py 26 ; pad |
| L4-P05 | 20.733 | clear A ; type A git init -b main 26 ; type A git status 26 ; pad |
| L4-P07 | 38.025 | clear A ; type A ls -a 26 ; type A cat .env 26 ; pad |
| L4-P08 | 58.316 | clear A ; type A code . 26 ; hold 1500 ; code focus ; code fullscreen ; code newfile ; code type .env
logs/ ; code save C:\course\04\orders-report\.gitignore ; focus A ; type A git status 26 ; pad |
| L4-P10 | 80.733 | clear A ; type A git add . 26 ; type A git status 26 ; type A git commit -m "Add daily orders report" 26 ; type A git log --oneline 26 ; pad |
| L4-P12 | 98.381 | clear A ; code quickopen scripts/report.py ; code goto 6 ; code key {END}^+{LEFT} ; code type True ; code key ^s ; focus A ; type A python scripts/report.py 26 ; type A git diff 26 ; pad |
| L4-P13 | 121.45 | clear A ; type A git add scripts/report.py 26 ; type A git commit -m "Count paid orders only" 26 ; type A git log 26 ; pad |
| L4-P15 | 138.348 | clear A ; type A rm scripts/report.py 26 ; type A python scripts/report.py 26 ; type A git status 26 ; type A git restore scripts/report.py 26 ; type A python scripts/report.py 26 ; pad |
| L4-P16 | 158.522 | clear A ; type A cd ../leak-test 26 ; type A git init -b main 26 ; type A git add . 26 ; type A git commit -m "Add settings" 26 ; type A git rm .env 26 ; type A git commit -m "Remove password" 26 ; type A ls -a 26 ; pad |
| L4-P17 | 178.209 | clear A ; type A git log -p | grep PASSWORD 26 ; type A cd ../orders-report 26 ; pad |
| L4-P19 | 195.707 | clear A ; type A git switch -c count-units 22 ; code quickopen scripts/report.py ; code goto 7 ; code key {END}^+{LEFT} ; code type True ; code key ^s ; focus A ; type A python scripts/report.py 22 ; type A git add scripts/report.py 22 ; type A git commit -m "Show total units" 22 ; pad |
| L4-P20 | 214.966 | clear A ; type A git switch main 26 ; type A python scripts/report.py 26 ; type A git switch count-units 26 ; type A python scripts/report.py 26 ; type A git switch main 26 ; pad |
| L4-P21 | 234.11 | clear A ; type A git merge count-units 26 ; type A python scripts/report.py 26 ; pad |
| L4-P01 | 251.523 | clear A ; type A ls scripts 26 ; type A rm scripts/report.py 26 ; type A ls scripts 26 ; type A git restore scripts/report.py 26 ; type A ls scripts 26 ; hold 4000 ; pad |
