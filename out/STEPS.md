| beat | verb | at (s) | args |
|---|---|---|---|
| L4-P03 | clear | 4.101 | A |
| L4-P03 | type | 5.927 | A cd /c/course 26 |
| L4-P03 | type | 6.856 | A mkdir 04 26 |
| L4-P03 | type | 7.638 | A cd 04 26 |
| L4-P03 | type | 8.315 | A cp ~/Downloads/start_project.py ~/Downloads/check_repo.py . 26 |
| L4-P03 | type | 10.714 | A ls 26 |
| L4-P03 | type | 11.291 | A python start_project.py 26 |
| L4-P03 | type | 12.527 | A cd orders-report 26 |
| L4-P03 | type | 13.536 | A python scripts/report.py 26 |
| L4-P03 | pad | 14.84 |  |
| L4-P05 | clear | 20.734 | A |
| L4-P05 | type | 21.778 | A git init -b main 26 |
| L4-P05 | type | 22.811 | A git status 26 |
| L4-P05 | pad | 23.641 |  |
| L4-P07 | clear | 38.026 | A |
| L4-P07 | type | 39.067 | A ls -a 26 |
| L4-P07 | type | 39.734 | A cat .env 26 |
| L4-P07 | pad | 40.511 |  |
| L4-P08 | clear | 58.317 | A |
| L4-P08 | type | 59.359 | A code . 26 |
| L4-P08 | hold | 60.061 | 1500 |
| L4-P08 | code | 61.562 | focus |
| L4-P08 | code | 62.066 | fullscreen |
| L4-P08 | code | 66.944 | newfile |
| L4-P08 | code | 68.677 | type .env
logs/ |
| L4-P08 | code | 70.431 | save C:\course\04\orders-report\.gitignore |
| L4-P08 | focus | 79.263 | A |
| L4-P08 | type | 79.681 | A git status 26 |
| L4-P08 | pad | 80.477 |  |
| L4-P10 | clear | 80.734 | A |
| L4-P10 | type | 81.778 | A git add . 26 |
| L4-P10 | type | 82.586 | A git status 26 |
| L4-P10 | type | 83.435 | A git commit -m "Add daily orders report" 26 |
| L4-P10 | type | 85.195 | A git log --oneline 26 |
| L4-P10 | pad | 86.234 |  |
| L4-P12 | clear | 98.382 | A |
| L4-P12 | code | 99.423 | quickopen scripts/report.py |
| L4-P12 | code | 104.029 | goto 6 |
| L4-P12 | code | 107.258 | key {END}^+{LEFT} |
| L4-P12 | code | 108.684 | type True |
| L4-P12 | code | 109.907 | key ^s |
| L4-P12 | focus | 111.353 | A |
| L4-P12 | type | 111.789 | A python scripts/report.py 26 |
| L4-P12 | type | 112.961 | A git diff 26 |
| L4-P12 | pad | 113.737 |  |
| L4-P13 | clear | 121.452 | A |
| L4-P13 | type | 122.506 | A git add scripts/report.py 26 |
| L4-P13 | type | 123.823 | A git commit -m "Count paid orders only" 26 |
| L4-P13 | type | 125.548 | A git log 26 |
| L4-P13 | pad | 126.291 |  |
| L4-P15 | clear | 138.349 | A |
| L4-P15 | type | 139.385 | A rm scripts/report.py 26 |
| L4-P15 | type | 140.527 | A python scripts/report.py 26 |
| L4-P15 | type | 141.8 | A git status 26 |
| L4-P15 | type | 142.642 | A git restore scripts/report.py 26 |
| L4-P15 | type | 144.084 | A python scripts/report.py 26 |
| L4-P15 | pad | 145.362 |  |
| L4-P16 | clear | 158.523 | A |
| L4-P16 | type | 159.572 | A cd ../leak-test 26 |
| L4-P16 | type | 160.605 | A git init -b main 26 |
| L4-P16 | type | 161.62 | A git add . 26 |
| L4-P16 | type | 162.434 | A git commit -m "Add settings" 26 |
| L4-P16 | type | 163.844 | A git rm .env 26 |
| L4-P16 | type | 164.7 | A git commit -m "Remove password" 26 |
| L4-P16 | type | 166.204 | A ls -a 26 |
| L4-P16 | pad | 166.894 |  |
| L4-P17 | clear | 178.209 | A |
| L4-P17 | type | 179.252 | A git log -p | grep PASSWORD 26 |
| L4-P17 | type | 180.543 | A cd ../orders-report 26 |
| L4-P17 | pad | 181.608 |  |
| L4-P19 | clear | 195.722 | A |
| L4-P19 | type | 196.776 | A git switch -c count-units 22 |
| L4-P19 | code | 198.098 | quickopen scripts/report.py |
| L4-P19 | code | 202.742 | goto 7 |
| L4-P19 | code | 205.979 | key {END}^+{LEFT} |
| L4-P19 | code | 207.401 | type True |
| L4-P19 | code | 208.617 | key ^s |
| L4-P19 | focus | 210.101 | A |
| L4-P19 | type | 210.539 | A python scripts/report.py 22 |
| L4-P19 | type | 211.633 | A git add scripts/report.py 22 |
| L4-P19 | type | 212.92 | A git commit -m "Show total units" 22 |
| L4-P19 | pad | 214.424 |  |
| L4-P20 | clear | 214.967 | A |
| L4-P20 | type | 216.008 | A git switch main 26 |
| L4-P20 | type | 217.006 | A python scripts/report.py 26 |
| L4-P20 | type | 218.285 | A git switch count-units 26 |
| L4-P20 | type | 219.506 | A python scripts/report.py 26 |
| L4-P20 | type | 220.8 | A git switch main 26 |
| L4-P20 | pad | 221.803 |  |
| L4-P21 | clear | 234.111 | A |
| L4-P21 | type | 235.133 | A git merge count-units 26 |
| L4-P21 | type | 236.318 | A python scripts/report.py 26 |
| L4-P21 | pad | 237.612 |  |
| L4-P01 | clear | 251.524 | A |
| L4-P01 | type | 252.548 | A ls scripts 26 |
| L4-P01 | type | 253.384 | A rm scripts/report.py 26 |
| L4-P01 | type | 254.527 | A ls scripts 26 |
| L4-P01 | type | 255.356 | A git restore scripts/report.py 26 |
| L4-P01 | type | 256.803 | A ls scripts 26 |
| L4-P01 | hold | 257.608 | 4000 |
| L4-P01 | pad | 261.613 |  |
