| beat | starts at (s) | steps |
|---|---|---|
| L4-P27 | 3.825 | clear A ; type A git switch -c add-readme 26 ; hold 1200 ; code focus ; code fullscreen ; code newfile ; code type # Orders report ; hold 900 ; code type 

Counts paid orders. The data is made up. ; hold 900 ; code save C:\course\04\orders-report\README.md ; focus A ; type A git add README.md 26 ; type A git commit -m "Add README" 26 ; hold 1500 ; type A git status 26 ; hold 3000 ; pad |
| L4-P33 | 36.858 | clear A ; code quickopen README.md ; code key ^{END} ; hold 800 ; code type 

## Run

    python scripts/report.py ; hold 900 ; code key ^s ; hold 1500 ; focus A ; type A git add README.md 26 ; type A git commit -m "Explain how to run the report" 26 ; hold 1500 ; type A git log --oneline -3 26 ; hold 3500 ; pad |
