| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P01 | clear | 3.84 | A |
| L3-P01 | hold | 5.293 | 862 |
| L3-P01 | type | 6.175 | A curl http://localhost:8000/orders/1003 26 |
| L3-P01 | hold | 8.365 | 16080 |
| L3-P03 | clear | 24.461 | A |
| L3-P03 | type | 25.892 | A cd /c/course 37 |
| L3-P03 | hold | 27.414 | 1792 |
| L3-P03 | type | 29.221 | A mkdir 03 26 |
| L3-P03 | hold | 30.443 | 1270 |
| L3-P03 | type | 31.724 | A cd 03 26 |
| L3-P03 | hold | 32.849 | 732 |
| L3-P03 | type | 33.581 | A mkdir scripts logs 26 |
| L3-P03 | hold | 35.133 | 1388 |
| L3-P03 | type | 36.527 | A cp ~/Downloads/orders_api.py ~/Downloads/check_api.py scripts/ 26 |
| L3-P03 | hold | 39.475 | 1640 |
| L3-P03 | type | 41.121 | A ls scripts 26 |
| L3-P03 | hold | 42.422 | 3540 |
| L3-P04 | kill8000 | 45.978 |  |
| L3-P04 | resize | 46.661 | A 0 700 761 |
| L3-P04 | clear | 47.288 | A |
| L3-P04 | type | 48.733 | A python scripts/orders_api.py 18 |
| L3-P04 | hold | 50.52 | 10300 |
| L3-P04 | launchB | 60.834 |  |
| L3-P04 | clear | 62.721 | B |
| L3-P04 | type | 64.162 | B cd /c/course/03 18 |
| L3-P04 | hold | 65.604 | 3300 |
| L3-P05 | clear | 68.909 | B |
| L3-P05 | type | 70.342 | B curl http://localhost:8000/orders/1003 19 |
| L3-P05 | hold | 72.483 | 15660 |
| L3-P08 | clear | 88.164 | B |
| L3-P08 | hold | 89.618 | 226 |
| L3-P08 | type | 89.855 | B ping -4 -n 1 example.com 26 |
| L3-P08 | hold | 91.585 | 16200 |
| L3-P11 | clear | 107.797 | B |
| L3-P11 | type | 109.237 | B curl http://localhost:9000/orders/1003 18 |
| L3-P11 | hold | 111.377 | 19060 |
| L3-P12 | clear | 130.441 | B |
| L3-P12 | type | 131.879 | B curl -i http://localhost:8000/orders/1003 18 |
| L3-P12 | hold | 134.095 | 15780 |
| L3-P14 | clear | 149.884 | B |
| L3-P14 | type | 151.332 | B curl -v http://localhost:8000/orders/1003 18 |
| L3-P14 | hold | 153.532 | 15020 |
| L3-P17 | clear | 168.571 | B |
| L3-P17 | type | 170.005 | B curl -s http://localhost:8000/orders/1003 | python -m json.tool 18 |
| L3-P17 | hold | 172.858 | 16940 |
| L3-P19 | clear | 189.814 | B |
| L3-P19 | type | 191.244 | B curl -s http://localhost:8000/orders 18 |
| L3-P19 | hold | 193.332 | 5968 |
| L3-P19 | type | 199.309 | B curl -s http://localhost:8000/orders | python -m json.tool | grep order_id | wc -l 26 |
| L3-P19 | hold | 202.884 | 10120 |
| L3-P21 | clear | 213.021 | B |
| L3-P21 | hold | 214.473 | 1686 |
| L3-P21 | type | 216.168 | B curl -i -H "Content-Type: application/json" -d '{"product":"Tea 250 g","quantity":2}' http://localhost:8000/orders 26 |
| L3-P21 | hold | 220.582 | 13640 |
| L3-P22 | clear | 234.24 | B |
| L3-P22 | hold | 235.678 | 6250 |
| L3-P22 | key | 241.936 | B up |
| L3-P22 | key | 242.82 | B up |
| L3-P22 | hold | 243.703 | 850 |
| L3-P22 | key | 244.566 | B enter |
| L3-P22 | hold | 245.452 | 10750 |
| L3-P24 | clear | 256.215 | B |
| L3-P24 | type | 257.645 | B curl -i http://localhost:8000/orders/9999 18 |
| L3-P24 | hold | 259.882 | 16900 |
| L3-P25 | clear | 276.797 | B |
| L3-P25 | type | 278.224 | B curl -i http://localhost:8000/report 18 |
| L3-P25 | hold | 280.29 | 15700 |
| L3-P27 | clear | 296.007 | B |
| L3-P27 | type | 297.44 | B curl http://localhost:8000/slow 18 |
| L3-P27 | hold | 299.383 | 5500 |
| L3-P27 | key | 304.884 | B ctrlc |
| L3-P27 | type | 306.211 | B curl --max-time 3 http://localhost:8000/slow 18 |
| L3-P27 | hold | 308.457 | 9360 |
| L3-P29 | clear | 317.824 | B |
| L3-P29 | type | 319.265 | B curl https://localhost:8000/orders/1003 18 |
| L3-P29 | hold | 321.389 | 7198 |
| L3-P29 | type | 328.6 | B curl -I https://example.com 26 |
| L3-P29 | hold | 330.422 | 7560 |
| L3-P33 | clear | 337.987 | B |
| L3-P33 | type | 339.432 | B curl -i http://localhost:8000/orders/1007 18 |
| L3-P33 | hold | 341.63 | 5784 |
| L3-P33 | type | 347.423 | B curl -s -i http://localhost:8000/orders/1007 > logs/order_1007.txt 26 |
| L3-P33 | hold | 350.482 | 4202 |
| L3-P33 | type | 354.687 | B cat logs/order_1007.txt 26 |
| L3-P33 | hold | 356.372 | 6560 |
| L3-P34 | clear | 362.964 | B |
| L3-P34 | type | 364.4 | B python scripts/check_api.py 18 |
| L3-P34 | hold | 366.202 | 17820 |
| L3-P35 | hold | 384.027 | 400 |
| L3-P35 | focus | 384.435 | A |
| L3-P35 | hold | 384.847 | 1550 |
| L3-P35 | key | 386.412 | A ctrlc |
| L3-P35 | hold | 387.741 | 2350 |
| L3-P35 | focus | 390.106 | B |
| L3-P35 | type | 390.548 | B curl http://localhost:8000/orders/1003 18 |
| L3-P35 | hold | 392.677 | 13120 |
