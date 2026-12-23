| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P01 | clear | 3.838 | A |
| L3-P01 | hold | 5.278 | 412 |
| L3-P01 | type | 5.701 | A curl http://localhost:8000/orders/1003 26 |
| L3-P01 | hold | 7.879 | 16080 |
| L3-P03 | clear | 23.991 | A |
| L3-P03 | type | 25.409 | A cd /c/course 18 |
| L3-P03 | hold | 26.721 | 1792 |
| L3-P03 | type | 28.517 | A mkdir 03 26 |
| L3-P03 | hold | 29.736 | 1270 |
| L3-P03 | type | 31.014 | A cd 03 26 |
| L3-P03 | hold | 32.146 | 732 |
| L3-P03 | type | 32.885 | A mkdir scripts logs 26 |
| L3-P03 | hold | 34.441 | 1388 |
| L3-P03 | type | 35.829 | A cp ~/Downloads/orders_api.py ~/Downloads/check_api.py scripts/ 26 |
| L3-P03 | hold | 38.759 | 1640 |
| L3-P03 | type | 40.404 | A ls scripts 26 |
| L3-P03 | hold | 41.691 | 3540 |
| L3-P04 | kill8000 | 45.236 |  |
| L3-P04 | clear | 45.8 | A |
| L3-P04 | type | 47.259 | A python scripts/orders_api.py 18 |
| L3-P04 | hold | 49.089 | 9200 |
| L3-P04 | launchB | 58.298 |  |
| L3-P04 | clear | 60.191 | B |
| L3-P04 | type | 61.617 | B cd /c/course/03 18 |
| L3-P04 | hold | 63.029 | 3300 |
| L3-P05 | clear | 66.333 | B |
| L3-P05 | type | 67.751 | B curl http://localhost:8000/orders/1003 18 |
| L3-P05 | hold | 69.886 | 15660 |
| L3-P08 | clear | 85.562 | B |
| L3-P08 | type | 87.003 | B ping -4 -n 1 example.com 18 |
| L3-P08 | hold | 88.66 | 16200 |
| L3-P11 | clear | 104.863 | B |
| L3-P11 | type | 106.295 | B curl http://localhost:9000/orders/1003 18 |
| L3-P11 | hold | 108.453 | 19060 |
| L3-P12 | clear | 127.525 | B |
| L3-P12 | type | 128.968 | B curl -i http://localhost:8000/orders/1003 18 |
| L3-P12 | hold | 131.155 | 15780 |
| L3-P14 | clear | 146.936 | B |
| L3-P14 | type | 148.391 | B curl -v http://localhost:8000/orders/1003 18 |
| L3-P14 | hold | 150.567 | 15020 |
| L3-P17 | clear | 165.597 | B |
| L3-P17 | type | 167.029 | B curl -s http://localhost:8000/orders/1003 | python -m json.tool 18 |
| L3-P17 | hold | 169.919 | 16940 |
| L3-P19 | clear | 186.872 | B |
| L3-P19 | type | 188.315 | B curl -s http://localhost:8000/orders 18 |
| L3-P19 | hold | 190.365 | 5968 |
| L3-P19 | type | 196.332 | B curl -s http://localhost:8000/orders | python -m json.tool | grep order_id | wc -l 26 |
| L3-P19 | hold | 199.893 | 10120 |
| L3-P21 | clear | 210.028 | B |
| L3-P21 | hold | 211.457 | 1236 |
| L3-P21 | type | 212.715 | B curl -i -H "Content-Type: application/json" -d '{"product":"Tea 250 g","quantity":2}' http://localhost:8000/orders 26 |
| L3-P21 | hold | 217.272 | 13640 |
| L3-P22 | clear | 230.921 | B |
| L3-P22 | hold | 232.349 | 5800 |
| L3-P22 | key | 238.169 | B up |
| L3-P22 | key | 239.064 | B up |
| L3-P22 | hold | 239.943 | 400 |
| L3-P22 | key | 240.351 | B enter |
| L3-P22 | hold | 241.223 | 10300 |
| L3-P24 | clear | 251.546 | B |
| L3-P24 | type | 253.007 | B curl -i http://localhost:8000/orders/9999 18 |
| L3-P24 | hold | 255.248 | 16900 |
| L3-P25 | clear | 272.15 | B |
| L3-P25 | type | 273.578 | B curl -i http://localhost:8000/report 18 |
| L3-P25 | hold | 275.578 | 15700 |
| L3-P27 | clear | 291.297 | B |
| L3-P27 | type | 292.737 | B curl http://localhost:8000/slow 18 |
| L3-P27 | hold | 294.646 | 5500 |
| L3-P27 | key | 300.149 | B ctrlc |
| L3-P27 | type | 301.47 | B curl --max-time 3 http://localhost:8000/slow 18 |
| L3-P27 | hold | 303.753 | 9360 |
| L3-P29 | clear | 313.127 | B |
| L3-P29 | type | 314.56 | B curl https://localhost:8000/orders/1003 18 |
| L3-P29 | hold | 316.707 | 7198 |
| L3-P29 | type | 323.92 | B curl -I https://example.com 26 |
| L3-P29 | hold | 325.752 | 7560 |
| L3-P33 | clear | 333.322 | B |
| L3-P33 | type | 334.784 | B curl -i http://localhost:8000/orders/1007 18 |
| L3-P33 | hold | 336.944 | 5784 |
| L3-P33 | type | 342.752 | B curl -s -i http://localhost:8000/orders/1007 > logs/order_1007.txt 26 |
| L3-P33 | hold | 345.85 | 4202 |
| L3-P33 | type | 350.053 | B cat logs/order_1007.txt 26 |
| L3-P33 | hold | 351.625 | 6560 |
| L3-P34 | clear | 358.2 | B |
| L3-P34 | type | 359.65 | B python scripts/check_api.py 18 |
| L3-P34 | hold | 361.439 | 17820 |
| L3-P35 | clear | 379.278 | A |
| L3-P35 | hold | 380.751 | 200 |
| L3-P35 | focus | 380.956 | A |
| L3-P35 | hold | 381.383 | 200 |
| L3-P35 | key | 381.583 | A ctrlc |
| L3-P35 | hold | 382.916 | 1900 |
| L3-P35 | focus | 384.82 | B |
| L3-P35 | type | 385.231 | B curl http://localhost:8000/orders/1003 18 |
| L3-P35 | hold | 387.371 | 13120 |
