| beat | starts at (s) | steps |
|---|---|---|
| L4-C25 | 3.824 | type A cd /c/course/04/orders-report 26 ; hold 800 ; clear A ; hold 700 ; type A git remote add origin https://github.com/sanadahmed732/course-audit-evidence.git 26 ; hold 1500 ; type A git remote -v 26 ; hold 3000 ; hold 4000 ; type A git push origin main:orders-report 26 ; hold 10000 ; pad |
| L4-C17 | 32.433 | type A cd /c/course/04/leak-test 26 ; hold 800 ; clear A ; hold 700 ; type A git log -p | grep PASSWORD 26 ; hold 2500 ; type A git log -p | grep PASSWORD > /c/course/04/secret-check.txt 26 ; hold 2000 ; type A cat /c/course/04/secret-check.txt 26 ; hold 1500 ; type A ls -a 26 ; hold 1200 ; type A git log --oneline 26 ; pad |
| L4-C-PUSHCHECK | 52.175 | type A cd /c/course/04/orders-report 26 ; hold 500 ; type A git ls-remote origin orders-report > /c/course/04/push-check.txt 26 ; hold 2000 ; type A cat /c/course/04/push-check.txt 26 ; pad |
