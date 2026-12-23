| beat | verb | at (s) | args |
|---|---|---|---|
| L4-P25 | clear | 3.983 | A |
| L4-P25 | type | 5.793 | A git remote add origin https://github.com/YOUR-NAME/orders-report.git 26 |
| L4-P25 | type | 8.434 | A git remote -v 26 |
| L4-P25 | type | 9.377 | A git push -u origin main 26 |
| L4-P25 | hold | 10.634 | 7000 |
| L4-P25 | key | 17.636 | A ctrlc |
| L4-P25 | pad | 18.451 |  |
| L4-P27 | clear | 20.489 | A |
| L4-P27 | type | 21.535 | A git switch -c add-readme 26 |
| L4-P27 | code | 22.815 | focus |
| L4-P27 | code | 23.331 | newfile |
| L4-P27 | code | 25.415 | type # Orders report

Counts paid orders. The data is made up. |
| L4-P27 | code | 27.891 | save C:\course\04\orders-report\README.md |
| L4-P27 | focus | 36.831 | A |
| L4-P27 | type | 37.245 | A git add README.md 26 |
| L4-P27 | type | 38.307 | A git commit -m "Add README" 26 |
| L4-P27 | type | 39.652 | A git status 26 |
| L4-P27 | pad | 40.49 |  |
| L4-P33 | clear | 40.501 | A |
| L4-P33 | code | 41.528 | quickopen README.md |
| L4-P33 | code | 46.12 | key ^{END} |
| L4-P33 | code | 47.545 | type 
## Run

    python scripts/report.py |
| L4-P33 | code | 50.439 | key ^s |
| L4-P33 | focus | 51.899 | A |
| L4-P33 | type | 52.309 | A git add README.md 26 |
| L4-P33 | type | 53.37 | A git commit -m "Explain how to run the report" 26 |
| L4-P33 | type | 55.314 | A git log --oneline -3 26 |
| L4-P33 | pad | 56.469 |  |
| L4-P34 | clear | 57.425 | A |
| L4-P34 | type | 58.453 | A git switch main 26 |
| L4-P34 | type | 59.493 | A git merge --no-ff add-readme -m "Merge the readme branch" 26 |
| L4-P34 | type | 61.834 | A git log --oneline --graph -4 26 |
| L4-P34 | type | 63.243 | A git branch 26 |
| L4-P34 | pad | 64.081 |  |
| L4-P35 | clear | 72.91 | A |
| L4-P35 | type | 73.95 | A git switch main 26 |
| L4-P35 | type | 74.948 | A git log --oneline -1 26 |
| L4-P35 | hold | 76.104 | 3000 |
| L4-P35 | type | 79.108 | A git log --oneline -3 26 |
| L4-P35 | hold | 80.265 | 4000 |
| L4-P35 | pad | 84.269 |  |
| L4-P39 | clear | 88.402 | A |
| L4-P39 | type | 89.433 | A git switch main 26 |
| L4-P39 | type | 90.36 | A python scripts/report.py 26 |
| L4-P39 | type | 91.536 | A git merge --no-ff show-biggest -m "Merge the biggest order" 26 |
| L4-P39 | type | 93.692 | A python scripts/report.py 26 |
| L4-P39 | pad | 94.879 |  |
| L4-P40 | clear | 104.056 | A |
| L4-P40 | type | 105.097 | A python ../check_repo.py 26 |
| L4-P40 | hold | 106.35 | 4000 |
| L4-P40 | pad | 110.363 |  |
