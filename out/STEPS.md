| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P11 | clear | 3.85 | A |
| L3-P11 | type | 5.302 | A mkdir -p /c/course/03/scripts /c/course/03/logs && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 |
| L3-P11 | hold | 8.55 | 2500 |
| L3-P11 | kill8000 | 11.057 |  |
| L3-P11 | type | 11.72 | A python scripts/orders_api.py 15 |
| L3-P11 | hold | 13.184 | 3000 |
| L3-P11 | launchB | 16.185 |  |
| L3-P11 | clear | 18.09 | B |
| L3-P11 | type | 19.523 | B cd /c/course/03 15 |
| L3-P11 | hold | 20.768 | 1500 |
| L3-P11 | type | 22.27 | B curl -s http://localhost:8000/orders 18 |
| L3-P11 | hold | 24.322 | 4000 |
| L3-P11 | clear | 28.332 | B |
| L3-P11 | hold | 29.772 | 800 |
| L3-P11 | type | 30.578 | B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l 30 |
| L3-P11 | hold | 33.877 | 7000 |
| L3-P12 | clear | 41.024 | B |
| L3-P12 | hold | 42.462 | 800 |
| L3-P12 | type | 43.269 | B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l; echo END 30 |
| L3-P12 | hold | 46.861 | 7000 |
| L3-P13 | clear | 53.887 | B |
| L3-P13 | hold | 55.333 | 800 |
| L3-P13 | type | 56.139 | B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l > /tmp/c.txt; cat /tmp/c.txt 30 |
| L3-P13 | hold | 60.317 | 7000 |
| L3-P14 | clear | 67.346 | B |
| L3-P14 | hold | 68.784 | 800 |
| L3-P14 | type | 69.591 | B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l | cat 30 |
| L3-P14 | hold | 73.035 | 7000 |
| L3-P15 | clear | 80.067 | B |
| L3-P15 | hold | 81.506 | 800 |
| L3-P15 | type | 82.311 | B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l; echo 30 |
| L3-P15 | hold | 85.769 | 7000 |
