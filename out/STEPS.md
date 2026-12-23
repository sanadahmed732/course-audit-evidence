| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P01 | clear | 3.84 | A |
| L3-P01 | hold | 4.869 | 862 |
| L3-P01 | type | 5.76 | A curl http://localhost:8000/orders/1003 26 |
| L3-P01 | hold | 7.532 | 16080 |
| L3-P03 | clear | 23.634 | A |
| L3-P03 | type | 24.66 | A cd /c/course 37 |
| L3-P03 | hold | 25.765 | 1792 |
| L3-P03 | type | 27.567 | A mkdir 03 26 |
| L3-P03 | hold | 28.393 | 1270 |
| L3-P03 | type | 29.675 | A cd 03 26 |
| L3-P03 | hold | 30.41 | 732 |
| L3-P03 | type | 31.148 | A mkdir scripts logs 26 |
| L3-P03 | hold | 32.292 | 1388 |
| L3-P03 | type | 33.685 | A cp ~/Downloads/orders_api.py ~/Downloads/check_api.py scripts/ 26 |
| L3-P03 | hold | 36.206 | 1640 |
| L3-P03 | type | 37.846 | A ls scripts 26 |
| L3-P03 | hold | 38.742 | 3540 |
| L3-P04 | kill8000 | 42.294 |  |
| L3-P04 | type | 43.093 | A python scripts/orders_api.py 18 |
| L3-P04 | hold | 44.497 | 9900 |
| L3-P04 | resize | 54.411 | A 0 700 |
| L3-P04 | launchB | 55.046 |  |
| L3-P04 | clear | 56.932 | B |
| L3-P04 | type | 57.974 | B cd /c/course/03 18 |
| L3-P04 | hold | 58.99 | 3300 |
| L3-P05 | clear | 62.302 | B |
| L3-P05 | type | 63.345 | B curl http://localhost:8000/orders/1003 19 |
| L3-P05 | hold | 65.04 | 15660 |
| L3-P08 | clear | 80.705 | B |
| L3-P08 | hold | 81.746 | 226 |
| L3-P08 | type | 81.984 | B ping -4 -n 1 example.com 26 |
| L3-P08 | hold | 83.314 | 16200 |
| L3-P11 | clear | 99.52 | B |
| L3-P11 | type | 100.562 | B curl http://localhost:9000/orders/1003 18 |
| L3-P11 | hold | 102.259 | 19060 |
| L3-P12 | clear | 121.326 | B |
| L3-P12 | type | 122.357 | B curl -i http://localhost:8000/orders/1003 18 |
| L3-P12 | hold | 124.177 | 15780 |
| L3-P14 | clear | 139.968 | B |
| L3-P14 | type | 140.999 | B curl -v http://localhost:8000/orders/1003 18 |
| L3-P14 | hold | 142.778 | 15020 |
| L3-P17 | clear | 157.817 | B |
| L3-P17 | type | 158.86 | B curl -s http://localhost:8000/orders/1003 | python -m json.tool 18 |
| L3-P17 | hold | 161.3 | 16940 |
| L3-P19 | clear | 178.251 | B |
| L3-P19 | type | 179.281 | B curl -s http://localhost:8000/orders 18 |
| L3-P19 | hold | 180.893 | 5968 |
| L3-P19 | type | 186.866 | B curl -s http://localhost:8000/orders | python -m json.tool | grep order_id | wc -l 26 |
| L3-P19 | hold | 190.035 | 10120 |
| L3-P21 | clear | 200.16 | B |
| L3-P21 | hold | 201.201 | 1686 |
| L3-P21 | type | 202.895 | B curl -i -H "Content-Type: application/json" -d '{"product":"Tea 250 g","quantity":2}' http://localhost:8000/orders 26 |
| L3-P21 | hold | 207.067 | 13640 |
| L3-P22 | clear | 220.71 | B |
| L3-P22 | hold | 221.747 | 6250 |
| L3-P22 | key | 228.007 | B up |
| L3-P22 | key | 228.499 | B up |
| L3-P22 | hold | 228.974 | 850 |
| L3-P22 | key | 229.828 | B enter |
| L3-P22 | hold | 230.303 | 10750 |
| L3-P24 | clear | 241.056 | B |
| L3-P24 | type | 242.098 | B curl -i http://localhost:8000/orders/9999 18 |
| L3-P24 | hold | 243.937 | 16900 |
| L3-P25 | clear | 260.841 | B |
| L3-P25 | type | 261.878 | B curl -i http://localhost:8000/report 18 |
| L3-P25 | hold | 263.543 | 15700 |
| L3-P27 | clear | 279.259 | B |
| L3-P27 | type | 280.3 | B curl http://localhost:8000/slow 18 |
| L3-P27 | hold | 281.814 | 5500 |
| L3-P27 | key | 287.317 | B ctrlc |
| L3-P27 | type | 288.237 | B curl --max-time 3 http://localhost:8000/slow 18 |
| L3-P27 | hold | 290.089 | 9360 |
| L3-P29 | clear | 299.455 | B |
| L3-P29 | type | 300.493 | B curl https://localhost:8000/orders/1003 18 |
| L3-P29 | hold | 302.142 | 7198 |
| L3-P29 | type | 309.35 | B curl -I https://example.com 26 |
| L3-P29 | hold | 310.778 | 7560 |
| L3-P33 | clear | 318.359 | B |
| L3-P33 | type | 319.39 | B curl -i http://localhost:8000/orders/1007 18 |
| L3-P33 | hold | 321.181 | 5784 |
| L3-P33 | type | 326.975 | B curl -s -i http://localhost:8000/orders/1007 > logs/order_1007.txt 26 |
| L3-P33 | hold | 329.639 | 4202 |
| L3-P33 | type | 333.852 | B cat logs/order_1007.txt 26 |
| L3-P33 | hold | 335.146 | 6560 |
| L3-P34 | clear | 341.725 | B |
| L3-P34 | type | 342.741 | B python scripts/check_api.py 18 |
| L3-P34 | hold | 344.08 | 17820 |
| L3-P35 | hold | 361.918 | 400 |
| L3-P35 | focus | 362.327 | A |
| L3-P35 | hold | 362.328 | 1550 |
| L3-P35 | key | 363.896 | A ctrlc |
| L3-P35 | hold | 364.816 | 2350 |
| L3-P35 | focus | 367.167 | B |
| L3-P35 | type | 367.168 | B curl http://localhost:8000/orders/1003 18 |
| L3-P35 | hold | 368.86 | 13120 |
