| beat | starts at (s) | steps |
|---|---|---|
| L3-P18 | 3.834 | clear A ; type A mkdir -p /c/course/03/scripts /c/course/03/logs && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 ; hold 2500 ; kill8000 ; type A python scripts/orders_api.py 15 ; hold 3000 ; launchB ; clear B ; type B cd /c/course/03 15 ; hold 1500 ; type B echo T1; curl -s http://localhost:8000/orders | python -m json.tool | grep -o order_id | /usr/bin/wc -l; echo T2 26 ; hold 6000 |
| L3-P19 | 32.761 | clear B ; hold 1500 ; type B curl -s http://localhost:8000/orders 18 ; hold 3500 ; type B curl -s http://localhost:8000/orders | python -m json.tool | grep -o order_id | /usr/bin/wc -l 26 ; hold 18000 |
