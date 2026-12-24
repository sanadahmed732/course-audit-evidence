| beat | starts at (s) | steps |
|---|---|---|
| L3-P11 | 3.841 | clear A ; type A mkdir -p /c/course/03/scripts /c/course/03/logs && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 ; hold 2500 ; kill8000 ; type A python scripts/orders_api.py 15 ; hold 3000 ; launchB ; clear B ; type B cd /c/course/03 15 ; hold 1500 ; type B curl -s http://localhost:8000/orders 18 ; hold 4000 ; clear B ; hold 800 ; type B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l 30 ; hold 7000 |
| L3-P12 | 41.023 | clear B ; hold 800 ; type B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l; echo END 30 ; hold 7000 |
| L3-P13 | 53.885 | clear B ; hold 800 ; type B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l > /tmp/c.txt; cat /tmp/c.txt 30 ; hold 7000 |
| L3-P14 | 67.345 | clear B ; hold 800 ; type B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l | cat 30 ; hold 7000 |
| L3-P15 | 80.066 | clear B ; hold 800 ; type B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l; echo 30 ; hold 7000 |
