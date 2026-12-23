| beat | verb | at (s) | args |
|---|---|---|---|
| L4-C25 | type | 3.834 | A cd /c/course/04/orders-report 26 |
| L4-C25 | hold | 5.728 | 800 |
| L4-C25 | clear | 6.546 | A |
| L4-C25 | hold | 7.575 | 700 |
| L4-C25 | type | 8.277 | A git remote add origin https://github.com/sanadahmed732/course-audit-evidence.git 26 |
| L4-C25 | hold | 11.355 | 1500 |
| L4-C25 | type | 12.856 | A git remote -v 26 |
| L4-C25 | hold | 13.791 | 3000 |
| L4-C25 | hold | 16.795 | 4000 |
| L4-C25 | type | 20.797 | A git push origin main:orders-report 26 |
| L4-C25 | hold | 22.412 | 10000 |
| L4-C25 | pad | 32.421 |  |
| L4-C17 | type | 32.435 | A cd /c/course/04/leak-test 26 |
| L4-C17 | hold | 33.735 | 800 |
| L4-C17 | clear | 34.54 | A |
| L4-C17 | hold | 35.566 | 700 |
| L4-C17 | type | 36.278 | A git log -p | grep PASSWORD 26 |
| L4-C17 | hold | 37.623 | 2500 |
| L4-C17 | type | 40.124 | A git log -p | grep PASSWORD > /c/course/04/secret-check.txt 26 |
| L4-C17 | hold | 42.481 | 2000 |
| L4-C17 | type | 44.489 | A cat /c/course/04/secret-check.txt 26 |
| L4-C17 | hold | 46.054 | 1500 |
| L4-C17 | type | 47.555 | A ls -a 26 |
| L4-C17 | hold | 48.242 | 1200 |
| L4-C17 | type | 49.47 | A git log --oneline 26 |
| L4-C17 | pad | 50.514 |  |
| L4-C-PUSHCHECK | type | 52.176 | A cd /c/course/04/orders-report 26 |
| L4-C-PUSHCHECK | hold | 53.614 | 500 |
| L4-C-PUSHCHECK | type | 54.119 | A git ls-remote origin orders-report > /c/course/04/push-check.txt 26 |
| L4-C-PUSHCHECK | hold | 56.666 | 2000 |
| L4-C-PUSHCHECK | type | 58.675 | A cat /c/course/04/push-check.txt 26 |
| L4-C-PUSHCHECK | pad | 60.179 |  |
