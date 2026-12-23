| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P01 | clear | 3.84 | A |
| L3-P01 | hold | 5.302 | 412 |
| L3-P01 | type | 5.728 | A curl http://localhost:8000/orders/1003 26 |
| L3-P01 | hold | 7.909 | 16080 |
| L3-P03 | clear | 24.022 | A |
| L3-P03 | type | 25.456 | A cd /c/course 18 |
| L3-P03 | hold | 26.82 | 1792 |
| L3-P03 | type | 28.624 | A mkdir 03 26 |
| L3-P03 | hold | 29.834 | 1270 |
| L3-P03 | type | 31.125 | A cd 03 26 |
| L3-P03 | hold | 32.257 | 732 |
| L3-P03 | type | 32.989 | A mkdir scripts logs 26 |
| L3-P03 | hold | 34.534 | 1388 |
| L3-P03 | type | 35.924 | A cp ~/Downloads/orders_api.py ~/Downloads/check_api.py scripts/ 26 |
| L3-P03 | hold | 38.862 | 1640 |
| L3-P03 | type | 40.503 | A ls scripts 26 |
| L3-P03 | hold | 41.805 | 3540 |
| L3-P04 | kill8000 | 45.353 |  |
| L3-P04 | clear | 46.119 | A |
| L3-P04 | type | 47.555 | A python scripts/orders_api.py 18 |
| L3-P04 | hold | 49.321 | 9200 |
| L3-P04 | launchB | 58.532 |  |
| L3-P04 | clear | 60.42 | B |
| L3-P04 | type | 61.859 | B cd /c/course/03 18 |
| L3-P04 | hold | 63.3 | 3300 |
| L3-P05 | clear | 66.626 | B |
| L3-P05 | type | 68.048 | B curl http://localhost:8000/orders/1003 18 |
| L3-P05 | hold | 70.199 | 15660 |
| L3-P08 | clear | 85.871 | B |
| L3-P08 | type | 87.309 | B ping -4 -n 1 example.com 18 |
| L3-P08 | hold | 89.02 | 16200 |
| L3-P11 | clear | 105.232 | B |
| L3-P11 | type | 106.658 | B curl http://localhost:9000/orders/1003 18 |
| L3-P11 | hold | 108.794 | 19060 |
| L3-P12 | clear | 127.86 | B |
| L3-P12 | type | 129.298 | B curl -i http://localhost:8000/orders/1003 18 |
| L3-P12 | hold | 131.534 | 15780 |
| L3-P14 | clear | 147.322 | B |
| L3-P14 | type | 148.746 | B curl -v http://localhost:8000/orders/1003 18 |
| L3-P14 | hold | 150.996 | 15020 |
| L3-P17 | clear | 166.021 | B |
| L3-P17 | type | 167.466 | B curl -s http://localhost:8000/orders/1003 | python -m json.tool 18 |
| L3-P17 | hold | 170.349 | 16940 |
| L3-P19 | clear | 187.314 | B |
| L3-P19 | type | 188.771 | B curl -s http://localhost:8000/orders 18 |
| L3-P19 | hold | 190.826 | 5968 |
| L3-P19 | type | 196.805 | B curl -s http://localhost:8000/orders | python -m json.tool | grep order_id | wc -l 26 |
| L3-P19 | hold | 200.386 | 10120 |
| L3-P21 | clear | 210.52 | B |
| L3-P21 | hold | 211.958 | 1236 |
| L3-P21 | type | 213.209 | B curl -i -H "Content-Type: application/json" -d '{"product":"Tea 250 g","quantity":2}' http://localhost:8000/orders 26 |
| L3-P21 | hold | 217.819 | 13640 |
| L3-P22 | clear | 231.473 | B |
| L3-P22 | hold | 232.91 | 5800 |
| L3-P22 | key | 238.737 | B up |
| L3-P22 | key | 239.614 | B up |
| L3-P22 | hold | 240.498 | 400 |
| L3-P22 | key | 240.909 | B enter |
| L3-P22 | hold | 241.797 | 10300 |
| L3-P24 | clear | 252.102 | B |
| L3-P24 | type | 253.541 | B curl -i http://localhost:8000/orders/9999 18 |
| L3-P24 | hold | 255.672 | 16900 |
| L3-P25 | clear | 272.578 | B |
| L3-P25 | type | 274.016 | B curl -i http://localhost:8000/report 18 |
| L3-P25 | hold | 276.092 | 15700 |
| L3-P27 | clear | 291.815 | B |
| L3-P27 | type | 293.274 | B curl http://localhost:8000/slow 18 |
| L3-P27 | hold | 295.179 | 5500 |
| L3-P27 | key | 300.69 | B ctrlc |
| L3-P27 | type | 302.032 | B curl --max-time 3 http://localhost:8000/slow 18 |
| L3-P27 | hold | 304.312 | 9360 |
| L3-P29 | clear | 313.69 | B |
| L3-P29 | type | 315.129 | B curl https://localhost:8000/orders/1003 18 |
| L3-P29 | hold | 317.316 | 7198 |
| L3-P29 | type | 324.523 | B curl -I https://example.com 26 |
| L3-P29 | hold | 326.393 | 7560 |
| L3-P33 | clear | 333.964 | B |
| L3-P33 | type | 335.387 | B curl -i http://localhost:8000/orders/1007 18 |
| L3-P33 | hold | 337.621 | 5784 |
| L3-P33 | type | 343.413 | B curl -s -i http://localhost:8000/orders/1007 > logs/order_1007.txt 26 |
| L3-P33 | hold | 346.488 | 4202 |
| L3-P33 | type | 350.699 | B cat logs/order_1007.txt 26 |
| L3-P33 | hold | 352.401 | 6560 |
| L3-P34 | clear | 358.977 | B |
| L3-P34 | type | 360.412 | B python scripts/check_api.py 18 |
| L3-P34 | hold | 362.191 | 17820 |
| L3-P35 | hold | 380.022 | 400 |
| L3-P35 | focus | 380.431 | A |
| L3-P35 | hold | 380.86 | 1200 |
| L3-P35 | key | 382.063 | A ctrlc |
| L3-P35 | hold | 383.396 | 1900 |
| L3-P35 | focus | 385.311 | B |
| L3-P35 | type | 385.754 | B curl http://localhost:8000/orders/1003 18 |
| L3-P35 | hold | 387.88 | 13120 |
