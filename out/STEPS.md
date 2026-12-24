| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P19 | clear | 3.83 | A |
| L3-P19 | type | 5.282 | A mkdir -p /c/course/03/scripts /c/course/03/logs && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 |
| L3-P19 | hold | 8.563 | 2500 |
| L3-P19 | kill8000 | 11.063 |  |
| L3-P19 | type | 11.827 | A python scripts/orders_api.py 15 |
| L3-P19 | hold | 13.298 | 3000 |
| L3-P19 | launchB | 16.305 |  |
| L3-P19 | clear | 18.195 | B |
| L3-P19 | type | 19.645 | B cd /c/course/03 15 |
| L3-P19 | hold | 20.915 | 1200 |
| L3-P19 | type | 22.116 | B echo W1; type wc; echo X1 18 |
| L3-P19 | hold | 23.873 | 3000 |
| L3-P19 | type | 26.894 | B echo W2; command -v wc; echo X2 18 |
| L3-P19 | hold | 28.827 | 3000 |
| L3-P19 | type | 31.835 | B echo W3; echo hi | /usr/bin/wc -l; echo X3 18 |
| L3-P19 | hold | 34.036 | 3000 |
| L3-P19 | type | 37.043 | B echo W4; echo hi | command wc -l; echo X4 18 |
| L3-P19 | hold | 39.245 | 3000 |
| L3-P19 | type | 42.252 | B echo W5; echo hi | wc -l; echo "exit=$?" 18 |
| L3-P19 | hold | 44.423 | 3500 |
| L3-P19 | type | 47.936 | B echo W6; curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l; echo X6 18 |
| L3-P19 | hold | 51.661 | 4000 |
| L3-P19 | type | 55.663 | B echo W7; ls -l /usr/bin/wc; head -c 60 /usr/bin/wc | od -c | head -3; echo X7 18 |
| L3-P19 | hold | 58.935 | 4000 |
