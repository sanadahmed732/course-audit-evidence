| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P01 | clear | 3.836 | A |
| L3-P01 | hold | 5.319 | 862 |
| L3-P01 | type | 6.205 | A curl http://localhost:8000/orders/1003 26 |
| L3-P01 | hold | 8.361 | 16080 |
| L3-P03 | clear | 24.453 | A |
| L3-P03 | type | 25.888 | A cd /c/course 37 |
| L3-P03 | hold | 27.395 | 1792 |
| L3-P03 | type | 29.197 | A mkdir 03 26 |
| L3-P03 | hold | 30.423 | 1270 |
| L3-P03 | type | 31.7 | A cd 03 26 |
| L3-P03 | hold | 32.842 | 732 |
| L3-P03 | type | 33.574 | A mkdir scripts logs 26 |
| L3-P03 | hold | 35.122 | 1388 |
| L3-P03 | type | 36.514 | A cp ~/Downloads/orders_api.py ~/Downloads/check_api.py scripts/ 26 |
| L3-P03 | hold | 39.463 | 1640 |
| L3-P03 | type | 41.106 | A ls scripts 26 |
| L3-P03 | hold | 42.391 | 3540 |
| L3-P04 | kill8000 | 45.941 |  |
| L3-P04 | clear | 46.72 | A |
| L3-P04 | resize | 48.144 | A 0 1920 761 |
| L3-P04 | type | 48.766 | A python scripts/orders_api.py 18 |
| L3-P04 | hold | 50.551 | 9700 |
| L3-P04 | launchB | 60.261 |  |
| L3-P04 | clear | 62.147 | B |
| L3-P04 | type | 63.57 | B cd /c/course/03 36 |
| L3-P04 | hold | 65.268 | 3300 |
| L3-P05 | clear | 68.581 | B |
| L3-P05 | type | 70.019 | B curl http://localhost:8000/orders/1003 19 |
| L3-P05 | hold | 72.174 | 15660 |
| L3-P08 | clear | 87.849 | B |
| L3-P08 | hold | 89.303 | 226 |
| L3-P08 | type | 89.541 | B ping -4 -n 1 example.com 26 |
| L3-P08 | hold | 91.296 | 16200 |
| L3-P11 | clear | 107.503 | B |
| L3-P11 | type | 108.941 | B curl http://localhost:9000/orders/1003 18 |
| L3-P11 | hold | 111.064 | 19060 |
| L3-P12 | clear | 130.131 | B |
| L3-P12 | type | 131.569 | B curl -i http://localhost:8000/orders/1003 18 |
| L3-P12 | hold | 133.748 | 15780 |
| L3-P14 | clear | 149.531 | B |
| L3-P14 | type | 150.968 | B curl -v http://localhost:8000/orders/1003 18 |
| L3-P14 | hold | 153.139 | 15020 |
| L3-P17 | clear | 168.169 | B |
| L3-P17 | type | 169.608 | B curl -s http://localhost:8000/orders/1003 | python -m json.tool 18 |
| L3-P17 | hold | 172.461 | 16940 |
| L3-P19 | clear | 189.419 | B |
| L3-P19 | type | 190.858 | B curl -s http://localhost:8000/orders 18 |
| L3-P19 | hold | 192.936 | 5968 |
| L3-P19 | type | 198.908 | B curl -s http://localhost:8000/orders | python -m json.tool | grep order_id | wc -l 26 |
| L3-P19 | hold | 202.509 | 10120 |
| L3-P21 | clear | 212.646 | B |
| L3-P21 | hold | 214.067 | 1686 |
| L3-P21 | type | 215.763 | B curl -i -H "Content-Type: application/json" -d '{"product":"Tea 250 g","quantity":2}' http://localhost:8000/orders 26 |
| L3-P21 | hold | 220.355 | 13640 |
| L3-P22 | clear | 234.013 | B |
| L3-P22 | hold | 235.45 | 6250 |
| L3-P22 | key | 241.706 | B up |
| L3-P22 | key | 242.594 | B up |
| L3-P22 | hold | 243.481 | 850 |
| L3-P22 | key | 244.335 | B enter |
| L3-P22 | hold | 245.224 | 10750 |
| L3-P24 | clear | 255.981 | B |
| L3-P24 | type | 257.418 | B curl -i http://localhost:8000/orders/9999 18 |
| L3-P24 | hold | 259.667 | 16900 |
| L3-P25 | clear | 276.583 | B |
| L3-P25 | type | 278.011 | B curl -i http://localhost:8000/report 18 |
| L3-P25 | hold | 280.082 | 15700 |
| L3-P27 | clear | 295.793 | B |
| L3-P27 | type | 297.232 | B curl http://localhost:8000/slow 18 |
| L3-P27 | hold | 299.123 | 5500 |
| L3-P27 | key | 304.619 | B ctrlc |
| L3-P27 | type | 305.939 | B curl --max-time 3 http://localhost:8000/slow 18 |
| L3-P27 | hold | 307.743 | 9360 |
| L3-P29 | clear | 317.107 | B |
| L3-P29 | type | 318.542 | B curl https://localhost:8000/orders/1003 18 |
| L3-P29 | hold | 320.713 | 7198 |
| L3-P29 | type | 327.921 | B curl -I https://example.com 26 |
| L3-P29 | hold | 329.778 | 7560 |
| L3-P33 | clear | 337.372 | B |
| L3-P33 | type | 338.839 | B curl -i http://localhost:8000/orders/1007 18 |
| L3-P33 | hold | 341.058 | 5784 |
| L3-P33 | type | 346.854 | B curl -s -i http://localhost:8000/orders/1007 > logs/order_1007.txt 26 |
| L3-P33 | hold | 349.91 | 4202 |
| L3-P33 | type | 354.119 | B cat logs/order_1007.txt 26 |
| L3-P33 | hold | 355.832 | 6560 |
| L3-P34 | clear | 362.424 | B |
| L3-P34 | type | 363.859 | B python scripts/check_api.py 18 |
| L3-P34 | hold | 365.651 | 17820 |
| L3-P35 | hold | 383.496 | 400 |
| L3-P35 | focus | 383.912 | A |
| L3-P35 | hold | 384.341 | 1550 |
| L3-P35 | key | 385.907 | A ctrlc |
| L3-P35 | hold | 387.228 | 2350 |
| L3-P35 | focus | 389.599 | B |
| L3-P35 | type | 390.028 | B curl http://localhost:8000/orders/1003 18 |
| L3-P35 | hold | 392.119 | 13120 |
