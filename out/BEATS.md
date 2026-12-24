| beat | starts at (s) | steps |
|---|---|---|
| L4-F25 | 3.831 | type A cd /c/course/04/orders-report 26 ; hold 800 ; clear A ; hold 4500 ; type A git remote add origin https://github.com/YOUR-NAME/orders-report.git 26 ; hold 1500 ; type A git remote -v 26 ; hold 5000 ; type A git push -u origin main 26 ; hold 6000 ; pad |
| L4-F27 | 29.564 | type A cd /c/course/04/orders-report 26 ; clear A ; hold 900 ; type A git switch -c add-readme 26 ; hold 1200 ; code focus ; code fullscreen ; code newfile ; code type # Orders report ; hold 900 ; code type 

Counts paid orders. The data is made up. ; hold 900 ; code save C:\course\04\orders-report\README.md ; focus A ; type A git add README.md 26 ; type A git commit -m "Add README" 26 ; hold 1500 ; type A git status 26 ; hold 3000 ; pad |
| L4-F33 | 64.547 | type A cd /c/course/04/orders-report 26 ; clear A ; code quickopen README.md ; code key ^{END} ; hold 800 ; code type 

## Run

    python scripts/report.py ; hold 900 ; code key ^s ; hold 1500 ; focus A ; type A git add README.md 26 ; type A git commit -m "Explain how to run the report" 26 ; hold 1500 ; type A git log --oneline -3 26 ; hold 3500 ; pad |
