| beat | verb | at (s) | args |
|---|---|---|---|
| L4-P25 | clear | 3.896 | A |
| L4-P25 | type | 5.728 | A git remote add origin https://github.com/YOUR-NAME/orders-report.git 26 |
| L4-P25 | type | 8.424 | A git remote -v 26 |
| L4-P25 | type | 9.36 | A git push -u origin main 26 |
| L4-P25 | hold | 10.602 | 7000 |
| L4-P25 | key | 17.617 | A ctrlc |
| L4-P25 | pad | 18.436 |  |
| L4-P27 | clear | 20.366 | A |
| L4-P27 | type | 21.393 | A git switch -c add-readme 26 |
| L4-P27 | code | 22.684 | focus |
| L4-P27 | code | 23.211 | newfile |
| L4-P27 | code | 25.335 | type # Orders report

Counts paid orders. The data is made up. |
| L4-P27 | code | 27.833 | save C:\course\04\orders-report\README.md |
| L4-P27 | focus | 36.607 | A |
| L4-P27 | type | 37.022 | A git add README.md 26 |
| L4-P27 | type | 38.081 | A git commit -m "Add README" 26 |
| L4-P27 | type | 39.424 | A git status 26 |
| L4-P27 | pad | 40.248 |  |
| L4-P33 | clear | 40.266 | A |
| L4-P33 | code | 41.302 | quickopen README.md |
| L4-P33 | code | 45.904 | key ^{END} |
| L4-P33 | code | 47.335 | type 
## Run

    python scripts/report.py |
| L4-P33 | code | 50.205 | key ^s |
| L4-P33 | focus | 51.661 | A |
| L4-P33 | type | 52.086 | A git add README.md 26 |
| L4-P33 | type | 53.142 | A git commit -m "Explain how to run the report" 26 |
| L4-P33 | type | 55.082 | A git log --oneline -3 26 |
| L4-P33 | pad | 56.235 |  |
| L4-P34 | clear | 57.204 | A |
| L4-P34 | type | 58.241 | A git switch main 26 |
| L4-P34 | type | 59.303 | A git merge --no-ff add-readme -m "Merge the readme branch" 26 |
| L4-P34 | type | 61.622 | A git log --oneline --graph -4 26 |
| L4-P34 | type | 63.025 | A git branch 26 |
| L4-P34 | pad | 63.862 |  |
| L4-P35 | clear | 72.689 | A |
| L4-P35 | type | 73.728 | A git switch main 26 |
| L4-P35 | type | 74.724 | A git log --oneline -1 26 |
| L4-P35 | hold | 75.873 | 3000 |
| L4-P35 | type | 78.876 | A git log --oneline -3 26 |
| L4-P35 | hold | 80.046 | 4000 |
| L4-P35 | pad | 84.057 |  |
| L4-P39 | clear | 88.195 | A |
| L4-P39 | type | 89.236 | A git switch main 26 |
| L4-P39 | type | 90.236 | A python scripts/report.py 26 |
| L4-P39 | type | 91.518 | A git merge --no-ff show-biggest -m "Merge the biggest order" 26 |
| L4-P39 | type | 93.965 | A python scripts/report.py 26 |
| L4-P39 | pad | 95.263 |  |
| L4-P40 | clear | 103.847 | A |
| L4-P40 | type | 104.883 | A python ../check_repo.py 26 |
| L4-P40 | hold | 106.133 | 4000 |
| L4-P40 | pad | 110.14 |  |
