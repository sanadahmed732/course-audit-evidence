| beat | verb | at (s) | args |
|---|---|---|---|
| L4-I19 | type | 3.82 | A cd /c/course/04/orders-report 26 |
| L4-I19 | clear | 5.722 | A |
| L4-I19 | type | 6.755 | A git switch -c count-units 26 |
| L4-I19 | hold | 8.062 | 200 |
| L4-I19 | code | 8.275 | focus |
| L4-I19 | code | 8.796 | key ^p |
| L4-I19 | code | 10.223 | waitms 300 |
| L4-I19 | code | 10.535 | type scripts/report.py |
| L4-I19 | code | 11.809 | key {ENTER} |
| L4-I19 | code | 13.246 | waitms 400 |
| L4-I19 | code | 13.647 | key ^g |
| L4-I19 | code | 15.078 | type 7 |
| L4-I19 | code | 16.264 | key {ENTER} |
| L4-I19 | code | 17.685 | waitms 200 |
| L4-I19 | code | 17.886 | key {END}^+{LEFT} |
| L4-I19 | code | 19.309 | type True |
| L4-I19 | code | 20.512 | key ^s |
| L4-I19 | focus | 21.971 | A |
| L4-I19 | type | 22.382 | A python scripts/report.py 26 |
| L4-I19 | hold | 23.565 | 400 |
| L4-I19 | type | 23.98 | A git add scripts/report.py 26 |
| L4-I19 | type | 25.255 | A git commit -m "Show total units" 26 |
| L4-I19 | hold | 26.787 | 600 |
| L4-I19 | pad | 27.403 |  |
