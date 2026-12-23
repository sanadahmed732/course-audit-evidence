| beat | starts at (s) | steps |
|---|---|---|
| L3-P19S | 3.825 | clear A ; type A mkdir -p /c/course/03/scripts && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 ; hold 2500 ; kill8000 ; type A python scripts/orders_api.py 15 ; hold 3000 ; launchB ; clear B ; type B cd /c/course/03 15 ; hold 800 ; type B curl -s http://localhost:8000/orders 18 ; hold 4200 ; type B curl -s http://localhost:8000/orders | grep -o order_id | wc -l 18 ; hold 6500 ; hold 2500 |
