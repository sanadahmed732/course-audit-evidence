| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P01 | clear | 3.858 | A |
| L3-P01 | hold | 5.325 | 807 |
| L3-P01 | type | 6.139 | A curl http://localhost:8000/orders/1003 26 |
| L3-P01 | hold | 8.342 | 15063 |
| L3-P03 | clear | 23.415 | A |
| L3-P03 | type | 24.858 | A cd /c/course 37 |
| L3-P03 | hold | 26.395 | 1919 |
| L3-P03 | type | 28.324 | A mkdir 03 26 |
| L3-P03 | hold | 29.554 | 1360 |
| L3-P03 | type | 30.922 | A cd 03 26 |
| L3-P03 | hold | 32.049 | 784 |
| L3-P03 | type | 32.838 | A mkdir scripts logs 26 |
| L3-P03 | hold | 34.376 | 1487 |
| L3-P03 | type | 35.863 | A cp ~/Downloads/orders_api.py ~/Downloads/check_api.py scripts/ 26 |
| L3-P03 | hold | 38.821 | 1757 |
| L3-P03 | type | 40.585 | A ls scripts 26 |
| L3-P03 | hold | 41.885 | 3791 |
| L3-P04 | kill8000 | 45.689 |  |
| L3-P04 | type | 46.467 | A python scripts/orders_api.py 18 |
| L3-P04 | hold | 48.257 | 9440 |
| L3-P04 | resize | 57.709 | A 0 700 |
| L3-P04 | launchB | 58.329 |  |
| L3-P04 | clear | 60.234 | B |
| L3-P04 | type | 61.672 | B cd /c/course/03 18 |
| L3-P04 | hold | 63.097 | 3147 |
| L3-P05 | clear | 66.264 | B |
| L3-P05 | type | 67.701 | B curl http://localhost:8000/orders/1003 19 |
| L3-P05 | hold | 69.81 | 14935 |
| L3-P08 | clear | 84.761 | B |
| L3-P08 | hold | 86.197 | 227 |
| L3-P08 | type | 86.435 | B ping -4 -n 1 example.com 26 |
| L3-P08 | hold | 88.162 | 16280 |
| L3-P11 | clear | 104.459 | B |
| L3-P11 | type | 105.895 | B curl http://localhost:9000/orders/1003 18 |
| L3-P11 | hold | 108.003 | 17028 |
| L3-P12 | clear | 125.058 | B |
| L3-P12 | type | 126.512 | B curl -i http://localhost:8000/orders/1003 18 |
| L3-P12 | hold | 128.777 | 16952 |
| L3-P14 | clear | 145.772 | B |
| L3-P14 | type | 147.226 | B curl -v http://localhost:8000/orders/1003 18 |
| L3-P14 | hold | 149.484 | 17530 |
| L3-P17 | clear | 167.032 | B |
| L3-P17 | type | 168.47 | B curl -s http://localhost:8000/orders/1003 | python -m json.tool 18 |
| L3-P17 | hold | 171.371 | 17023 |
| L3-P19 | clear | 188.408 | B |
| L3-P19 | type | 189.851 | B curl -s http://localhost:8000/orders 18 |
| L3-P19 | hold | 191.905 | 5308 |
| L3-P19 | type | 197.223 | B curl -s http://localhost:8000/orders | python -m json.tool | grep -o order_id | wc -l 26 |
| L3-P19 | hold | 200.931 | 9001 |
| L3-P21 | clear | 209.957 | B |
| L3-P21 | hold | 211.395 | 1593 |
| L3-P21 | type | 212.994 | B curl -i -H "Content-Type: application/json" -d '{"product":"Tea 250 g","quantity":2}' http://localhost:8000/orders 26 |
| L3-P21 | hold | 217.573 | 12889 |
| L3-P22 | clear | 230.466 | B |
| L3-P22 | hold | 231.906 | 6597 |
| L3-P22 | key | 238.504 | B up |
| L3-P22 | key | 239.4 | B up |
| L3-P22 | hold | 240.287 | 897 |
| L3-P22 | key | 241.204 | B enter |
| L3-P22 | hold | 242.092 | 11347 |
| L3-P24 | clear | 253.444 | B |
| L3-P24 | type | 254.882 | B curl -i http://localhost:8000/orders/9999 18 |
| L3-P24 | hold | 257.117 | 17766 |
| L3-P25 | clear | 274.912 | B |
| L3-P25 | type | 276.336 | B curl -i http://localhost:8000/report 18 |
| L3-P25 | hold | 278.331 | 17127 |
| L3-P27 | clear | 295.492 | B |
| L3-P27 | type | 296.951 | B curl http://localhost:8000/slow 18 |
| L3-P27 | hold | 298.842 | 6419 |
| L3-P27 | key | 305.268 | B ctrlc |
| L3-P27 | type | 306.585 | B curl --max-time 3 http://localhost:8000/slow 18 |
| L3-P27 | hold | 308.869 | 10924 |
| L3-P29 | clear | 319.821 | B |
| L3-P29 | type | 321.264 | B curl https://localhost:8000/orders/1003 18 |
| L3-P29 | hold | 323.418 | 7968 |
| L3-P29 | type | 331.401 | B curl -I https://example.com 26 |
| L3-P29 | hold | 333.223 | 8369 |
| L3-P33 | clear | 341.61 | B |
| L3-P33 | type | 343.051 | B curl -i http://localhost:8000/orders/1007 18 |
| L3-P33 | hold | 345.286 | 5414 |
| L3-P33 | type | 350.714 | B curl -s -i http://localhost:8000/orders/1007 > logs/order_1007.txt 26 |
| L3-P33 | hold | 353.793 | 3933 |
| L3-P33 | type | 357.742 | B cat logs/order_1007.txt 26 |
| L3-P33 | hold | 359.453 | 6140 |
| L3-P34 | clear | 365.625 | B |
| L3-P34 | type | 367.048 | B python scripts/check_api.py 18 |
| L3-P34 | hold | 368.812 | 17112 |
| L3-P35 | hold | 385.953 | 419 |
| L3-P35 | focus | 386.383 | A |
| L3-P35 | hold | 386.811 | 1625 |
| L3-P35 | key | 388.437 | A ctrlc |
| L3-P35 | hold | 389.763 | 2464 |
| L3-P35 | focus | 392.226 | B |
| L3-P35 | type | 392.638 | B curl http://localhost:8000/orders/1003 18 |
| L3-P35 | hold | 394.777 | 13756 |
