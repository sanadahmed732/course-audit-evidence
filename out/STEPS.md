| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P18 | clear | 3.848 | A |
| L3-P18 | type | 5.297 | A mkdir -p /c/course/03/scripts /c/course/03/logs && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 |
| L3-P18 | hold | 8.596 | 2500 |
| L3-P18 | kill8000 | 11.098 |  |
| L3-P18 | type | 11.845 | A python scripts/orders_api.py 15 |
| L3-P18 | hold | 13.37 | 3000 |
| L3-P18 | launchB | 16.373 |  |
| L3-P18 | clear | 18.279 | B |
| L3-P18 | type | 19.719 | B cd /c/course/03 15 |
| L3-P18 | hold | 20.978 | 1500 |
| L3-P18 | clear | 22.482 | B |
| L3-P18 | hold | 23.923 | 1200 |
| L3-P18 | type | 25.128 | B curl -s http://localhost:8000/orders 18 |
| L3-P18 | hold | 27.204 | 5000 |
| L3-P18 | type | 32.207 | B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l > /tmp/c.txt; cat /tmp/c.txt 30 |
| L3-P18 | hold | 36.514 | 14000 |
| L3-P19 | clear | 50.674 | B |
| L3-P19 | hold | 52.134 | 1200 |
| L3-P19 | type | 53.337 | B curl -s http://localhost:8000/orders 18 |
| L3-P19 | hold | 55.444 | 5000 |
| L3-P19 | type | 60.447 | B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l; echo 30 |
| L3-P19 | hold | 63.901 | 14000 |
