| beat | starts at (s) | steps |
|---|---|---|
| L3-P01 | 3.83 | clear A ; hold 862 ; type A curl http://localhost:8000/orders/1003 26 ; hold 16080 |
| L3-P03 | 23.633 | clear A ; type A cd /c/course 37 ; hold 1792 ; type A mkdir 03 26 ; hold 1270 ; type A cd 03 26 ; hold 732 ; type A mkdir scripts logs 26 ; hold 1388 ; type A cp ~/Downloads/orders_api.py ~/Downloads/check_api.py scripts/ 26 ; hold 1640 ; type A ls scripts 26 ; hold 3540 |
| L3-P04 | 42.293 | kill8000 ; type A python scripts/orders_api.py 18 ; hold 9900 ; resize A 0 700 ; launchB ; clear B ; type B cd /c/course/03 18 ; hold 3300 |
| L3-P05 | 62.3 | clear B ; type B curl http://localhost:8000/orders/1003 19 ; hold 15660 |
| L3-P08 | 80.704 | clear B ; hold 226 ; type B ping -4 -n 1 example.com 26 ; hold 16200 |
| L3-P11 | 99.519 | clear B ; type B curl http://localhost:9000/orders/1003 18 ; hold 19060 |
| L3-P12 | 121.325 | clear B ; type B curl -i http://localhost:8000/orders/1003 18 ; hold 15780 |
| L3-P14 | 139.967 | clear B ; type B curl -v http://localhost:8000/orders/1003 18 ; hold 15020 |
| L3-P17 | 157.816 | clear B ; type B curl -s http://localhost:8000/orders/1003 | python -m json.tool 18 ; hold 16940 |
| L3-P19 | 178.25 | clear B ; type B curl -s http://localhost:8000/orders 18 ; hold 5968 ; type B curl -s http://localhost:8000/orders | python -m json.tool | grep order_id | wc -l 26 ; hold 10120 |
| L3-P21 | 200.158 | clear B ; hold 1686 ; type B curl -i -H "Content-Type: application/json" -d '{"product":"Tea 250 g","quantity":2}' http://localhost:8000/orders 26 ; hold 13640 |
| L3-P22 | 220.709 | clear B ; hold 6250 ; key B up ; key B up ; hold 850 ; key B enter ; hold 10750 |
| L3-P24 | 241.055 | clear B ; type B curl -i http://localhost:8000/orders/9999 18 ; hold 16900 |
| L3-P25 | 260.84 | clear B ; type B curl -i http://localhost:8000/report 18 ; hold 15700 |
| L3-P27 | 279.257 | clear B ; type B curl http://localhost:8000/slow 18 ; hold 5500 ; key B ctrlc ; type B curl --max-time 3 http://localhost:8000/slow 18 ; hold 9360 |
| L3-P29 | 299.454 | clear B ; type B curl https://localhost:8000/orders/1003 18 ; hold 7198 ; type B curl -I https://example.com 26 ; hold 7560 |
| L3-P33 | 318.355 | clear B ; type B curl -i http://localhost:8000/orders/1007 18 ; hold 5784 ; type B curl -s -i http://localhost:8000/orders/1007 > logs/order_1007.txt 26 ; hold 4202 ; type B cat logs/order_1007.txt 26 ; hold 6560 |
| L3-P34 | 341.724 | clear B ; type B python scripts/check_api.py 18 ; hold 17820 |
| L3-P35 | 361.917 | hold 400 ; focus A ; hold 1550 ; key A ctrlc ; hold 2350 ; focus B ; type B curl http://localhost:8000/orders/1003 18 ; hold 13120 |
