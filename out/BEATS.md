| beat | starts at (s) | steps |
|---|---|---|
| L4-P25 | 3.826 | clear A ; type A git remote add origin https://github.com/YOUR-NAME/orders-report.git 26 ; type A git remote -v 26 ; type A git push -u origin main 26 ; hold 7000 ; key A ctrlc ; pad |
| L4-P27 | 20.365 | clear A ; type A git switch -c add-readme 26 ; code focus ; code newfile ; code type # Orders report

Counts paid orders. The data is made up. ; code save C:\course\04\orders-report\README.md ; focus A ; type A git add README.md 26 ; type A git commit -m "Add README" 26 ; type A git status 26 ; pad |
| L4-P33 | 40.265 | clear A ; code quickopen README.md ; code key ^{END} ; code type 
## Run

    python scripts/report.py ; code key ^s ; focus A ; type A git add README.md 26 ; type A git commit -m "Explain how to run the report" 26 ; type A git log --oneline -3 26 ; pad |
| L4-P34 | 57.202 | clear A ; type A git switch main 26 ; type A git merge --no-ff add-readme -m "Merge the readme branch" 26 ; type A git log --oneline --graph -4 26 ; type A git branch 26 ; pad |
| L4-P35 | 72.688 | clear A ; type A git switch main 26 ; type A git log --oneline -1 26 ; hold 3000 ; type A git log --oneline -3 26 ; hold 4000 ; pad |
| L4-P39 | 88.192 | clear A ; type A git switch main 26 ; type A python scripts/report.py 26 ; type A git merge --no-ff show-biggest -m "Merge the biggest order" 26 ; type A python scripts/report.py 26 ; pad |
| L4-P40 | 103.845 | clear A ; type A python ../check_repo.py 26 ; hold 4000 ; pad |
