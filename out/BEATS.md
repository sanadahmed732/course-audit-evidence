| beat | starts at (s) | steps |
|---|---|---|
| L3-P01 | 3.831 | clear A ; hold 862 ; type A curl http://localhost:8000/orders/1003 26 ; hold 16080 |
| L3-P03 | 24.46 | clear A ; type A cd /c/course 37 ; hold 1792 ; type A mkdir 03 26 ; hold 1270 ; type A cd 03 26 ; hold 732 ; type A mkdir scripts logs 26 ; hold 1388 ; type A cp ~/Downloads/orders_api.py ~/Downloads/check_api.py scripts/ 26 ; hold 1640 ; type A ls scripts 26 ; hold 3540 |
| L3-P04 | 45.976 | kill8000 ; resize A 0 700 761 ; clear A ; type A python scripts/orders_api.py 18 ; hold 10300 ; launchB ; clear B ; type B cd /c/course/03 18 ; hold 3300 |
| L3-P05 | 68.907 | clear B ; type B curl http://localhost:8000/orders/1003 19 ; hold 15660 |
| L3-P08 | 88.162 | clear B ; hold 226 ; type B ping -4 -n 1 example.com 26 ; hold 16200 |
| L3-P11 | 107.795 | clear B ; type B curl http://localhost:9000/orders/1003 18 ; hold 19060 |
| L3-P12 | 130.44 | clear B ; type B curl -i http://localhost:8000/orders/1003 18 ; hold 15780 |
| L3-P14 | 149.881 | clear B ; type B curl -v http://localhost:8000/orders/1003 18 ; hold 15020 |
| L3-P17 | 168.57 | clear B ; type B curl -s http://localhost:8000/orders/1003 | python -m json.tool 18 ; hold 16940 |
| L3-P19 | 189.81 | clear B ; type B curl -s http://localhost:8000/orders 18 ; hold 5968 ; type B curl -s http://localhost:8000/orders | python -m json.tool | grep order_id | wc -l 26 ; hold 10120 |
| L3-P21 | 213.019 | clear B ; hold 1686 ; type B curl -i -H "Content-Type: application/json" -d '{"product":"Tea 250 g","quantity":2}' http://localhost:8000/orders 26 ; hold 13640 |
| L3-P22 | 234.239 | clear B ; hold 6250 ; key B up ; key B up ; hold 850 ; key B enter ; hold 10750 |
| L3-P24 | 256.212 | clear B ; type B curl -i http://localhost:8000/orders/9999 18 ; hold 16900 |
| L3-P25 | 276.795 | clear B ; type B curl -i http://localhost:8000/report 18 ; hold 15700 |
| L3-P27 | 296.006 | clear B ; type B curl http://localhost:8000/slow 18 ; hold 5500 ; key B ctrlc ; type B curl --max-time 3 http://localhost:8000/slow 18 ; hold 9360 |
| L3-P29 | 317.821 | clear B ; type B curl https://localhost:8000/orders/1003 18 ; hold 7198 ; type B curl -I https://example.com 26 ; hold 7560 |
| L3-P33 | 337.985 | clear B ; type B curl -i http://localhost:8000/orders/1007 18 ; hold 5784 ; type B curl -s -i http://localhost:8000/orders/1007 > logs/order_1007.txt 26 ; hold 4202 ; type B cat logs/order_1007.txt 26 ; hold 6560 |
| L3-P34 | 362.963 | clear B ; type B python scripts/check_api.py 18 ; hold 17820 |
| L3-P35 | 384.026 | hold 400 ; focus A ; hold 1550 ; key A ctrlc ; hold 2350 ; focus B ; type B curl http://localhost:8000/orders/1003 18 ; hold 13120 |
