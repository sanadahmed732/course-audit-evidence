| beat | starts at (s) | steps |
|---|---|---|
| L3-P01 | 3.848 | clear A ; hold 807 ; type A curl http://localhost:8000/orders/1003 26 ; hold 15063 |
| L3-P03 | 23.414 | clear A ; type A cd /c/course 37 ; hold 1919 ; type A mkdir 03 26 ; hold 1360 ; type A cd 03 26 ; hold 784 ; type A mkdir scripts logs 26 ; hold 1487 ; type A cp ~/Downloads/orders_api.py ~/Downloads/check_api.py scripts/ 26 ; hold 1757 ; type A ls scripts 26 ; hold 3791 |
| L3-P04 | 45.688 | kill8000 ; type A python scripts/orders_api.py 18 ; hold 9440 ; resize A 0 700 ; launchB ; clear B ; type B cd /c/course/03 18 ; hold 3147 |
| L3-P05 | 66.263 | clear B ; type B curl http://localhost:8000/orders/1003 19 ; hold 14935 |
| L3-P08 | 84.76 | clear B ; hold 227 ; type B ping -4 -n 1 example.com 26 ; hold 16280 |
| L3-P11 | 104.457 | clear B ; type B curl http://localhost:9000/orders/1003 18 ; hold 17028 |
| L3-P12 | 125.057 | clear B ; type B curl -i http://localhost:8000/orders/1003 18 ; hold 16952 |
| L3-P14 | 145.769 | clear B ; type B curl -v http://localhost:8000/orders/1003 18 ; hold 17530 |
| L3-P17 | 167.031 | clear B ; type B curl -s http://localhost:8000/orders/1003 | python -m json.tool 18 ; hold 17023 |
| L3-P19 | 188.407 | clear B ; type B curl -s http://localhost:8000/orders 18 ; hold 5308 ; type B curl -s http://localhost:8000/orders | python -m json.tool | grep -o order_id | wc -l 26 ; hold 9001 |
| L3-P21 | 209.956 | clear B ; hold 1593 ; type B curl -i -H "Content-Type: application/json" -d '{"product":"Tea 250 g","quantity":2}' http://localhost:8000/orders 26 ; hold 12889 |
| L3-P22 | 230.465 | clear B ; hold 6597 ; key B up ; key B up ; hold 897 ; key B enter ; hold 11347 |
| L3-P24 | 253.442 | clear B ; type B curl -i http://localhost:8000/orders/9999 18 ; hold 17766 |
| L3-P25 | 274.91 | clear B ; type B curl -i http://localhost:8000/report 18 ; hold 17127 |
| L3-P27 | 295.49 | clear B ; type B curl http://localhost:8000/slow 18 ; hold 6419 ; key B ctrlc ; type B curl --max-time 3 http://localhost:8000/slow 18 ; hold 10924 |
| L3-P29 | 319.818 | clear B ; type B curl https://localhost:8000/orders/1003 18 ; hold 7968 ; type B curl -I https://example.com 26 ; hold 8369 |
| L3-P33 | 341.609 | clear B ; type B curl -i http://localhost:8000/orders/1007 18 ; hold 5414 ; type B curl -s -i http://localhost:8000/orders/1007 > logs/order_1007.txt 26 ; hold 3933 ; type B cat logs/order_1007.txt 26 ; hold 6140 |
| L3-P34 | 365.624 | clear B ; type B python scripts/check_api.py 18 ; hold 17112 |
| L3-P35 | 385.952 | hold 419 ; focus A ; hold 1625 ; key A ctrlc ; hold 2464 ; focus B ; type B curl http://localhost:8000/orders/1003 18 ; hold 13756 |
