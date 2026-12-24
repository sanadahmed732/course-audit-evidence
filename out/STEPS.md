| beat | verb | at (s) | args |
|---|---|---|---|
| L4-H19 | type | 3.836 | A cd /c/course/04/orders-report 26 |
| L4-H19 | clear | 5.635 | A |
| L4-H19 | type | 6.649 | A git switch -c count-units 26 |
| L4-H19 | hold | 7.871 | 400 |
| L4-H19 | code | 8.272 | focus |
| L4-H19 | code | 8.795 | key ^p |
| L4-H19 | code | 10.213 | waitms 400 |
| L4-H19 | code | 10.616 | type scripts/report.py |
| L4-H19 | code | 11.873 | key {ENTER} |
| L4-H19 | code | 13.3 | waitms 600 |
| L4-H19 | code | 13.912 | key ^g7{ENTER} |
| L4-H19 | code | 15.365 | waitms 400 |
| L4-H19 | code | 15.785 | key {END}^+{LEFT}True^s |
| L4-H19 | focus | 17.256 | A |
| L4-H19 | type | 17.67 | A python scripts/report.py 26 |
| L4-H19 | hold | 18.863 | 900 |
| L4-H19 | type | 19.78 | A git add scripts/report.py 26 |
| L4-H19 | type | 21.129 | A git commit -m "Show total units" 26 |
| L4-H19 | hold | 22.657 | 800 |
| L4-H19 | pad | 23.469 |  |
