| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P19P | clear | 3.842 | A |
| L3-P19P | type | 5.29 | A mkdir -p /c/course/03/scripts && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 |
| L3-P19P | hold | 8.28 | 2500 |
| L3-P19P | kill8000 | 10.793 |  |
| L3-P19P | type | 11.428 | A python scripts/orders_api.py 15 |
| L3-P19P | hold | 12.952 | 3000 |
| L3-P19P | launchB | 15.964 |  |
| L3-P19P | clear | 17.85 | B |
| L3-P19P | type | 19.297 | B cd /c/course/03 15 |
| L3-P19P | hold | 20.546 | 800 |
| L3-P19P | type | 21.353 | B echo V1; curl -s http://localhost:8000/orders | grep -o order_id | wc -l; echo E1 18 |
| L3-P19P | hold | 24.772 | 4000 |
| L3-P19P | type | 28.787 | B echo V2; curl -s http://localhost:8000/orders | grep -o order_id | wc -l; echo E2 18 |
| L3-P19P | hold | 32.22 | 4000 |
| L3-P19P | type | 36.222 | B echo V3; curl -s http://localhost:8000/orders | python -m json.tool | grep -o order_id | wc -l; echo E3 18 |
| L3-P19P | hold | 40.274 | 4000 |
| L3-P19P | type | 44.284 | B echo V4; curl -s http://localhost:8000/orders | grep -c order_id; echo E4 18 |
| L3-P19P | hold | 47.496 | 4000 |
| L3-P19P | type | 51.51 | B echo V5; curl -s http://localhost:8000/orders > logs/o.json; grep -o order_id logs/o.json | wc -l; echo E5 18 |
| L3-P19P | hold | 55.704 | 5000 |
