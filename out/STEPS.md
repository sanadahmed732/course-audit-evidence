| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P19 | clear | 3.853 | A |
| L3-P19 | type | 5.297 | A mkdir -p /c/course/03/scripts /c/course/03/logs && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 |
| L3-P19 | hold | 8.576 | 2500 |
| L3-P19 | kill8000 | 11.076 |  |
| L3-P19 | type | 11.85 | A python scripts/orders_api.py 15 |
| L3-P19 | hold | 13.364 | 3000 |
| L3-P19 | launchB | 16.373 |  |
| L3-P19 | clear | 18.275 | B |
| L3-P19 | type | 19.718 | B cd /c/course/03 15 |
| L3-P19 | hold | 20.939 | 1500 |
| L3-P19 | clear | 22.443 | B |
| L3-P19 | hold | 23.871 | 1200 |
| L3-P19 | type | 25.085 | B curl -s http://localhost:8000/orders 18 |
| L3-P19 | hold | 27.114 | 4000 |
| L3-P19 | type | 31.119 | B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l 26 |
| L3-P19 | hold | 34.371 | 18000 |
