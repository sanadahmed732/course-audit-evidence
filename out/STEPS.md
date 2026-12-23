| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P01 | clear | 3.848 | A |
| L3-P01 | hold | 5.303 | 412 |
| L3-P01 | type | 5.722 | A curl http://localhost:8000/orders/1003 26 |
| L3-P01 | hold | 7.898 | 16080 |
| L3-P03 | clear | 24.001 | A |
| L3-P03 | type | 25.437 | A cd /c/course 18 |
| L3-P03 | hold | 26.737 | 1792 |
| L3-P03 | type | 28.53 | A mkdir 03 26 |
| L3-P03 | hold | 29.754 | 1270 |
| L3-P03 | type | 31.036 | A cd 03 26 |
| L3-P03 | hold | 32.174 | 732 |
| L3-P03 | type | 32.914 | A mkdir scripts logs 26 |
| L3-P03 | hold | 34.454 | 1388 |
| L3-P03 | type | 35.844 | A cp ~/Downloads/orders_api.py ~/Downloads/check_api.py scripts/ 26 |
| L3-P03 | hold | 38.787 | 1640 |
| L3-P03 | type | 40.428 | A ls scripts 26 |
| L3-P03 | hold | 41.721 | 3540 |
| L3-P04 | kill8000 | 45.271 |  |
| L3-P04 | clear | 46.059 | A |
| L3-P04 | type | 47.492 | A python scripts/orders_api.py 18 |
| L3-P04 | hold | 49.305 | 9200 |
| L3-P04 | launchB | 58.52 |  |
| L3-P04 | clear | 60.428 | B |
| L3-P04 | type | 61.876 | B cd /c/course/03 18 |
| L3-P04 | hold | 63.322 | 3300 |
| L3-P05 | clear | 66.64 | B |
| L3-P05 | type | 68.102 | B curl http://localhost:8000/orders/1003 18 |
| L3-P05 | hold | 70.174 | 15660 |
| L3-P08 | clear | 85.843 | B |
| L3-P08 | type | 87.286 | B ping -4 -n 1 example.com 18 |
| L3-P08 | hold | 89.005 | 16200 |
| L3-P11 | clear | 105.226 | B |
| L3-P11 | type | 106.697 | B curl http://localhost:9000/orders/1003 18 |
| L3-P11 | hold | 108.88 | 19060 |
| L3-P12 | clear | 127.946 | B |
| L3-P12 | type | 129.396 | B curl -i http://localhost:8000/orders/1003 18 |
| L3-P12 | hold | 131.602 | 15780 |
| L3-P14 | clear | 147.393 | B |
| L3-P14 | type | 148.831 | B curl -v http://localhost:8000/orders/1003 18 |
| L3-P14 | hold | 151.052 | 15020 |
| L3-P17 | clear | 166.096 | B |
| L3-P17 | type | 167.529 | B curl -s http://localhost:8000/orders/1003 | python -m json.tool 18 |
| L3-P17 | hold | 170.487 | 16940 |
| L3-P19 | clear | 187.441 | B |
| L3-P19 | type | 188.879 | B curl -s http://localhost:8000/orders 18 |
| L3-P19 | hold | 190.963 | 5968 |
| L3-P19 | type | 196.938 | B curl -s http://localhost:8000/orders | python -m json.tool | grep order_id | wc -l 26 |
| L3-P19 | hold | 200.563 | 10120 |
| L3-P21 | clear | 210.697 | B |
| L3-P21 | hold | 212.146 | 1236 |
| L3-P21 | type | 213.405 | B curl -i -H "Content-Type: application/json" -d '{"product":"Tea 250 g","quantity":2}' http://localhost:8000/orders 26 |
| L3-P21 | hold | 218.028 | 13640 |
| L3-P22 | clear | 231.671 | B |
| L3-P22 | hold | 233.13 | 5800 |
| L3-P22 | key | 238.954 | B up |
| L3-P22 | key | 239.857 | B up |
| L3-P22 | hold | 240.749 | 400 |
| L3-P22 | key | 241.154 | B enter |
| L3-P22 | hold | 242.04 | 10300 |
| L3-P24 | clear | 252.361 | B |
| L3-P24 | type | 253.803 | B curl -i http://localhost:8000/orders/9999 18 |
| L3-P24 | hold | 256.068 | 16900 |
| L3-P25 | clear | 272.98 | B |
| L3-P25 | type | 274.421 | B curl -i http://localhost:8000/report 18 |
| L3-P25 | hold | 276.523 | 15700 |
| L3-P27 | clear | 292.236 | B |
| L3-P27 | type | 293.672 | B curl http://localhost:8000/slow 18 |
| L3-P27 | hold | 295.588 | 5500 |
| L3-P27 | key | 301.091 | B ctrlc |
| L3-P27 | type | 302.422 | B curl --max-time 3 http://localhost:8000/slow 18 |
| L3-P27 | hold | 304.755 | 9360 |
| L3-P29 | clear | 314.127 | B |
| L3-P29 | type | 315.561 | B curl https://localhost:8000/orders/1003 18 |
| L3-P29 | hold | 317.692 | 7198 |
| L3-P29 | type | 324.905 | B curl -I https://example.com 26 |
| L3-P29 | hold | 326.757 | 7560 |
| L3-P33 | clear | 334.329 | B |
| L3-P33 | type | 335.907 | B curl -i http://localhost:8000/orders/1007 18 |
| L3-P33 | hold | 338.176 | 5784 |
| L3-P33 | type | 343.975 | B curl -s -i http://localhost:8000/orders/1007 > logs/order_1007.txt 26 |
| L3-P33 | hold | 347.051 | 4202 |
| L3-P33 | type | 351.269 | B cat logs/order_1007.txt 26 |
| L3-P33 | hold | 352.979 | 6560 |
| L3-P34 | clear | 359.575 | B |
| L3-P34 | type | 361.024 | B python scripts/check_api.py 18 |
| L3-P34 | hold | 362.783 | 17820 |
| L3-P35 | hold | 380.612 | 400 |
| L3-P35 | focus | 381.02 | A |
| L3-P35 | hold | 381.462 | 1200 |
| L3-P35 | key | 382.666 | A ctrlc |
| L3-P35 | hold | 383.981 | 1900 |
| L3-P35 | focus | 385.891 | B |
| L3-P35 | type | 386.335 | B curl http://localhost:8000/orders/1003 18 |
| L3-P35 | hold | 388.505 | 13120 |
