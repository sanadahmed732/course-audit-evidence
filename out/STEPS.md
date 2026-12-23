| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P19R | clear | 3.831 | A |
| L3-P19R | type | 5.283 | A mkdir -p /c/course/03/scripts && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 |
| L3-P19R | hold | 8.248 | 2500 |
| L3-P19R | kill8000 | 10.754 |  |
| L3-P19R | type | 11.294 | A python scripts/orders_api.py 15 |
| L3-P19R | hold | 12.767 | 3000 |
| L3-P19R | launchB | 15.773 |  |
| L3-P19R | clear | 17.692 | B |
| L3-P19R | type | 19.111 | B cd /c/course/03 15 |
| L3-P19R | hold | 20.369 | 1500 |
| L3-P19R | type | 21.87 | B curl -s http://localhost:8000/orders | wc -l 20 |
| L3-P19R | hold | 24.148 | 2500 |
| L3-P19R | type | 26.656 | B curl -s http://localhost:8000/orders | python -m json.tool | wc -l 20 |
| L3-P19R | hold | 29.663 | 2500 |
| L3-P19R | clear | 32.164 | B |
| L3-P19R | type | 33.6 | B curl -s http://localhost:8000/orders 18 |
| L3-P19R | hold | 35.621 | 6500 |
| L3-P19R | type | 42.125 | B curl -s http://localhost:8000/orders | python -m json.tool | grep order_id | wc -l 26 |
| L3-P19R | hold | 45.626 | 13000 |
| L3-P19R | type | 58.634 | B echo DIAG-1 10 |
| L3-P19R | hold | 59.783 | 1500 |
| L3-P19R | type | 61.29 | B curl -s http://localhost:8000/orders | python -m json.tool | grep order_id | wc -l 20 |
| L3-P19R | hold | 64.794 | 3500 |
| L3-P19R | type | 68.3 | B curl -s http://localhost:8000/orders | python -m json.tool | grep -c order_id 20 |
| L3-P19R | hold | 71.569 | 3500 |
