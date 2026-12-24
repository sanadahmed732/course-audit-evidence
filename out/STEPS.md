| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P18 | clear | 3.84 | A |
| L3-P18 | type | 5.312 | A mkdir -p /c/course/03/scripts /c/course/03/logs && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 |
| L3-P18 | hold | 8.556 | 2500 |
| L3-P18 | kill8000 | 11.059 |  |
| L3-P18 | type | 11.576 | A python scripts/orders_api.py 15 |
| L3-P18 | hold | 13.064 | 3000 |
| L3-P18 | launchB | 16.065 |  |
| L3-P18 | clear | 17.975 | B |
| L3-P18 | type | 19.41 | B cd /c/course/03 15 |
| L3-P18 | hold | 20.647 | 1500 |
| L3-P18 | type | 22.149 | B echo T1; curl -s http://localhost:8000/orders | python -m json.tool | grep -o order_id | /usr/bin/wc -l; echo T2 26 |
| L3-P18 | hold | 26.724 | 6000 |
| L3-P19 | clear | 32.762 | B |
| L3-P19 | hold | 34.214 | 1500 |
| L3-P19 | type | 35.717 | B curl -s http://localhost:8000/orders 18 |
| L3-P19 | hold | 37.806 | 3500 |
| L3-P19 | type | 41.312 | B curl -s http://localhost:8000/orders | python -m json.tool | grep -o order_id | /usr/bin/wc -l 26 |
| L3-P19 | hold | 45.249 | 18000 |
