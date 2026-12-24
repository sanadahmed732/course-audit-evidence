| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P18 | clear | 3.846 | A |
| L3-P18 | type | 5.292 | A mkdir -p /c/course/03/scripts /c/course/03/logs && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 |
| L3-P18 | hold | 8.578 | 2500 |
| L3-P18 | kill8000 | 11.089 |  |
| L3-P18 | type | 11.675 | A python scripts/orders_api.py 15 |
| L3-P18 | hold | 13.138 | 3000 |
| L3-P18 | launchB | 16.14 |  |
| L3-P18 | clear | 18.039 | B |
| L3-P18 | type | 19.474 | B cd /c/course/03 15 |
| L3-P18 | hold | 20.757 | 1500 |
| L3-P18 | clear | 22.273 | B |
| L3-P18 | hold | 23.712 | 1500 |
| L3-P18 | type | 25.215 | B curl -s http://localhost:8000/orders 18 |
| L3-P18 | hold | 27.277 | 9000 |
| L3-P18 | type | 36.282 | B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l 26 |
| L3-P18 | hold | 39.558 | 12000 |
| L3-P19 | clear | 51.6 | B |
| L3-P19 | hold | 53.046 | 1500 |
| L3-P19 | type | 54.549 | B curl -s http://localhost:8000/orders; curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l 30 |
| L3-P19 | hold | 59.106 | 15000 |
