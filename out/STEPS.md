| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P01 | clear | 3.836 | A |
| L3-P01 | hold | 5.283 | 862 |
| L3-P01 | type | 6.155 | A curl http://localhost:8000/orders/1003 26 |
| L3-P01 | hold | 8.351 | 16080 |
| L3-P03 | clear | 24.443 | A |
| L3-P03 | type | 25.863 | A cd /c/course 37 |
| L3-P03 | hold | 27.383 | 1792 |
| L3-P03 | type | 29.188 | A mkdir 03 26 |
| L3-P03 | hold | 30.427 | 1270 |
| L3-P03 | type | 31.708 | A cd 03 26 |
| L3-P03 | hold | 32.846 | 732 |
| L3-P03 | type | 33.591 | A mkdir scripts logs 26 |
| L3-P03 | hold | 35.145 | 1388 |
| L3-P03 | type | 36.548 | A cp ~/Downloads/orders_api.py ~/Downloads/check_api.py scripts/ 26 |
| L3-P03 | hold | 39.484 | 1640 |
| L3-P03 | type | 41.132 | A ls scripts 26 |
| L3-P03 | hold | 42.428 | 3540 |
| L3-P04 | kill8000 | 45.976 |  |
| L3-P04 | type | 46.594 | A python scripts/orders_api.py 18 |
| L3-P04 | hold | 48.351 | 9900 |
| L3-P04 | resize | 58.266 | A 0 700 |
| L3-P04 | launchB | 58.904 |  |
| L3-P04 | clear | 60.804 | B |
| L3-P04 | type | 62.24 | B cd /c/course/03 18 |
| L3-P04 | hold | 63.67 | 3300 |
| L3-P05 | clear | 66.989 | B |
| L3-P05 | type | 68.427 | B curl http://localhost:8000/orders/1003 19 |
| L3-P05 | hold | 70.537 | 15660 |
| L3-P08 | clear | 86.214 | B |
| L3-P08 | hold | 87.653 | 226 |
| L3-P08 | type | 87.892 | B ping -4 -n 1 example.com 26 |
| L3-P08 | hold | 89.631 | 16200 |
| L3-P11 | clear | 105.837 | B |
| L3-P11 | type | 107.262 | B curl http://localhost:9000/orders/1003 18 |
| L3-P11 | hold | 109.399 | 19060 |
| L3-P12 | clear | 128.465 | B |
| L3-P12 | type | 129.891 | B curl -i http://localhost:8000/orders/1003 18 |
| L3-P12 | hold | 132.139 | 15780 |
| L3-P14 | clear | 147.923 | B |
| L3-P14 | type | 149.369 | B curl -v http://localhost:8000/orders/1003 18 |
| L3-P14 | hold | 151.542 | 15020 |
| L3-P17 | clear | 166.569 | B |
| L3-P17 | type | 168.008 | B curl -s http://localhost:8000/orders/1003 | python -m json.tool 18 |
| L3-P17 | hold | 170.889 | 16940 |
| L3-P19 | clear | 187.851 | B |
| L3-P19 | type | 189.292 | B curl -s http://localhost:8000/orders 18 |
| L3-P19 | hold | 191.395 | 5968 |
| L3-P19 | type | 197.374 | B curl -s http://localhost:8000/orders | python -m json.tool | grep order_id | wc -l 26 |
| L3-P19 | hold | 200.94 | 10120 |
| L3-P21 | clear | 211.067 | B |
| L3-P21 | hold | 212.505 | 1686 |
| L3-P21 | type | 214.2 | B curl -i -H "Content-Type: application/json" -d '{"product":"Tea 250 g","quantity":2}' http://localhost:8000/orders 26 |
| L3-P21 | hold | 218.789 | 13640 |
| L3-P22 | clear | 232.432 | B |
| L3-P22 | hold | 233.866 | 6250 |
| L3-P22 | key | 240.121 | B up |
| L3-P22 | key | 241.019 | B up |
| L3-P22 | hold | 241.9 | 850 |
| L3-P22 | key | 242.756 | B enter |
| L3-P22 | hold | 243.646 | 10750 |
| L3-P24 | clear | 254.409 | B |
| L3-P24 | type | 255.831 | B curl -i http://localhost:8000/orders/9999 18 |
| L3-P24 | hold | 258.146 | 16900 |
| L3-P25 | clear | 275.055 | B |
| L3-P25 | type | 276.475 | B curl -i http://localhost:8000/report 18 |
| L3-P25 | hold | 278.52 | 15700 |
| L3-P27 | clear | 294.226 | B |
| L3-P27 | type | 295.678 | B curl http://localhost:8000/slow 18 |
| L3-P27 | hold | 297.594 | 5500 |
| L3-P27 | key | 303.095 | B ctrlc |
| L3-P27 | type | 304.414 | B curl --max-time 3 http://localhost:8000/slow 18 |
| L3-P27 | hold | 306.735 | 9360 |
| L3-P29 | clear | 316.109 | B |
| L3-P29 | type | 317.534 | B curl https://localhost:8000/orders/1003 18 |
| L3-P29 | hold | 319.703 | 7198 |
| L3-P29 | type | 326.912 | B curl -I https://example.com 26 |
| L3-P29 | hold | 328.752 | 7560 |
| L3-P33 | clear | 336.321 | B |
| L3-P33 | type | 337.757 | B curl -i http://localhost:8000/orders/1007 18 |
| L3-P33 | hold | 339.943 | 5784 |
| L3-P33 | type | 345.744 | B curl -s -i http://localhost:8000/orders/1007 > logs/order_1007.txt 26 |
| L3-P33 | hold | 348.815 | 4202 |
| L3-P33 | type | 353.021 | B cat logs/order_1007.txt 26 |
| L3-P33 | hold | 354.734 | 6560 |
| L3-P34 | clear | 361.315 | B |
| L3-P34 | type | 362.74 | B python scripts/check_api.py 18 |
| L3-P34 | hold | 364.49 | 17820 |
| L3-P35 | hold | 382.325 | 400 |
| L3-P35 | focus | 382.734 | A |
| L3-P35 | hold | 383.147 | 1550 |
| L3-P35 | key | 384.714 | A ctrlc |
| L3-P35 | hold | 386.039 | 2350 |
| L3-P35 | focus | 388.39 | B |
| L3-P35 | type | 388.817 | B curl http://localhost:8000/orders/1003 18 |
| L3-P35 | hold | 390.912 | 13120 |
