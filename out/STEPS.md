| beat | verb | at (s) | args |
|---|---|---|---|
| L4-G08 | type | 3.847 | A cd /c/course/04/orders-report 26 |
| L4-G08 | clear | 5.724 | A |
| L4-G08 | type | 6.766 | A code . 26 |
| L4-G08 | hold | 7.48 | 1200 |
| L4-G08 | code | 8.681 | focus |
| L4-G08 | code | 9.186 | newfile |
| L4-G08 | code | 10.92 | type .env
logs/ |
| L4-G08 | code | 12.663 | save C:\course\04\orders-report\.gitignore 1800 500 1500 |
| L4-G08 | focus | 18.177 | A |
| L4-G08 | type | 18.595 | A git status 26 |
| L4-G08 | hold | 19.383 | 4000 |
| L4-G08 | pad | 23.384 |  |
| L4-GST1 | type | 23.401 | A git add . 26 |
| L4-GST1 | type | 24.193 | A git commit -m "Add daily orders report" 26 |
| L4-GST1 | type | 25.962 | A sed -i 's/ONLY_PAID = False/ONLY_PAID = True/' scripts/report.py 26 |
| L4-GST1 | type | 28.511 | A git add scripts/report.py 26 |
| L4-GST1 | type | 29.83 | A git commit -m "Count paid orders only" 26 |
| L4-GST1 | hold | 31.549 | 500 |
| L4-GST1 | pad | 32.062 |  |
| L4-G19 | clear | 32.067 | A |
| L4-G19 | type | 33.094 | A git switch -c count-units 26 |
| L4-G19 | hold | 34.404 | 600 |
| L4-G19 | code | 35.006 | focus |
| L4-G19 | code | 35.532 | key ^p |
| L4-G19 | code | 36.96 | waitms 500 |
| L4-G19 | code | 37.462 | type scripts/report.py |
| L4-G19 | code | 38.78 | key {ENTER} |
| L4-G19 | code | 40.219 | waitms 800 |
| L4-G19 | code | 41.019 | key ^g |
| L4-G19 | code | 42.465 | type 7 |
| L4-G19 | code | 43.639 | key {ENTER} |
| L4-G19 | code | 45.063 | waitms 400 |
| L4-G19 | code | 45.47 | key {END}^+{LEFT} |
| L4-G19 | code | 46.892 | type True |
| L4-G19 | code | 48.108 | key ^s |
| L4-G19 | focus | 49.608 | A |
| L4-G19 | type | 50.024 | A python scripts/report.py 26 |
| L4-G19 | hold | 51.225 | 1500 |
| L4-G19 | type | 52.728 | A git add scripts/report.py 26 |
| L4-G19 | type | 54.041 | A git commit -m "Show total units" 26 |
| L4-G19 | hold | 55.577 | 2000 |
| L4-G19 | pad | 57.58 |  |
| L4-GST2 | type | 57.643 | A git switch main 26 |
| L4-GST2 | type | 58.63 | A git merge --ff-only count-units 26 |
| L4-GST2 | type | 60.138 | A git switch -c show-biggest 26 |
| L4-GST2 | type | 61.526 | A sed -i 's/SHOW_BIGGEST = False/SHOW_BIGGEST = True/' scripts/report.py 26 |
| L4-GST2 | type | 64.257 | A git add scripts/report.py 26 |
| L4-GST2 | type | 65.576 | A git commit -m "Show the biggest order" 26 |
| L4-GST2 | type | 67.302 | A git switch main 26 |
| L4-GST2 | hold | 68.267 | 500 |
| L4-GST2 | pad | 68.768 |  |
| L4-G27 | clear | 68.771 | A |
| L4-G27 | type | 69.812 | A git switch -c add-readme 26 |
| L4-G27 | hold | 71.094 | 800 |
| L4-G27 | code | 71.899 | focus |
| L4-G27 | code | 72.421 | newfile |
| L4-G27 | code | 74.17 | type # Orders report |
| L4-G27 | hold | 75.437 | 600 |
| L4-G27 | code | 76.045 | type 

Counts paid orders. The data is made up. |
| L4-G27 | hold | 78.419 | 600 |
| L4-G27 | code | 79.03 | save C:\course\04\orders-report\README.md 1800 500 1500 |
| L4-G27 | focus | 84.712 | A |
| L4-G27 | type | 85.132 | A git add README.md 26 |
| L4-G27 | type | 86.112 | A git commit -m "Add README" 26 |
| L4-G27 | hold | 87.444 | 1200 |
| L4-G27 | type | 88.645 | A git status 26 |
| L4-G27 | hold | 89.49 | 2000 |
| L4-G27 | pad | 91.493 |  |
