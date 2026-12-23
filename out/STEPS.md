| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P19S | clear | 3.833 | A |
| L3-P19S | type | 5.288 | A mkdir -p /c/course/03/scripts && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 |
| L3-P19S | hold | 8.276 | 2500 |
| L3-P19S | kill8000 | 10.79 |  |
| L3-P19S | type | 11.465 | A python scripts/orders_api.py 15 |
| L3-P19S | hold | 12.947 | 3000 |
| L3-P19S | launchB | 15.955 |  |
| L3-P19S | clear | 17.837 | B |
| L3-P19S | type | 19.261 | B cd /c/course/03 15 |
| L3-P19S | hold | 20.515 | 800 |
| L3-P19S | type | 21.316 | B curl -s http://localhost:8000/orders 18 |
| L3-P19S | hold | 23.404 | 4200 |
| L3-P19S | type | 27.609 | B curl -s http://localhost:8000/orders | grep -o order_id | wc -l 18 |
| L3-P19S | hold | 30.449 | 6500 |
| L3-P19S | hold | 36.95 | 2500 |
