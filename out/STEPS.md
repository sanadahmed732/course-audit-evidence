| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P19 | clear | 3.839 | A |
| L3-P19 | type | 5.278 | A mkdir -p /c/course/03/scripts /c/course/03/logs && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 |
| L3-P19 | hold | 8.528 | 2500 |
| L3-P19 | kill8000 | 11.029 |  |
| L3-P19 | type | 11.622 | A python scripts/orders_api.py 15 |
| L3-P19 | hold | 13.128 | 3000 |
| L3-P19 | launchB | 16.129 |  |
| L3-P19 | clear | 18.036 | B |
| L3-P19 | type | 19.454 | B cd /c/course/03 15 |
| L3-P19 | hold | 20.716 | 1500 |
| L3-P19 | type | 22.222 | B curl -s http://localhost:8000/orders 18 |
| L3-P19 | hold | 24.182 | 3500 |
| L3-P19 | type | 27.698 | B curl -s http://localhost:8000/orders | python -m json.tool | grep -o order_id | grep -c '' 26 |
| L3-P19 | hold | 31.509 | 16000 |
