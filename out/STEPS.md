| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P02 | clear | 3.857 | A |
| L3-P02 | type | 5.307 | A python scripts/orders_api.py 35 |
| L3-P02 | hold | 7.566 | 1600 |
| L3-P02 | clear | 9.178 | B |
| L3-P02 | type | 10.651 | B mkdir data 35 |
| L3-P02 | hold | 12.118 | 700 |
| L3-P02 | type | 12.822 | B ls 35 |
| L3-P02 | hold | 13.901 | 2600 |
| L3-P03 | clear | 16.517 | B |
| L3-P03 | type | 17.952 | B curl -s http://localhost:8000/orders/9999 > logs/wrong.txt 35 |
| L3-P03 | hold | 21.579 | 900 |
| L3-P03 | type | 22.511 | B echo $? 35 |
| L3-P03 | hold | 23.811 | 700 |
| L3-P03 | type | 24.515 | B cat logs/wrong.txt 35 |
| L3-P03 | hold | 26.317 | 4000 |
| L3-P05 | clear | 30.332 | B |
| L3-P05 | type | 31.776 | B curl -s -o logs/try.txt -w "%{http_code}\n" http://localhost:8000/orders/9999 35 |
| L3-P05 | hold | 36.337 | 1400 |
| L3-P05 | type | 37.746 | B echo $? 35 |
| L3-P05 | hold | 39.03 | 3000 |
| L3-P06 | clear | 42.05 | B |
| L3-P06 | type | 43.497 | B curl -s -f -o data/order_9999.json http://localhost:8000/orders/9999 35 |
| L3-P06 | hold | 47.555 | 900 |
| L3-P06 | type | 48.472 | B echo $? 35 |
| L3-P06 | hold | 49.758 | 700 |
| L3-P06 | type | 50.469 | B ls data 35 |
| L3-P06 | hold | 51.753 | 3000 |
| L3-P07 | mkfile | 54.762 | C:\course\03\scripts\get_order.sh |
| L3-P07 | launchV | 54.765 | C:\course\03 |
| L3-P07 | hold | 59.153 | 2500 |
| L3-P07 | vkey | 61.663 | ctrl+p |
| L3-P07 | hold | 62.461 | 700 |
| L3-P07 | vtext | 63.163 | get_order 30 |
| L3-P07 | hold | 64.135 | 600 |
| L3-P07 | vkey | 64.755 | enter |
| L3-P07 | hold | 65.527 | 1200 |
| L3-P07 | vtext | 66.737 | #!/usr/bin/env bash 30 |
| L3-P07 | vkey | 68.019 | enter |
| L3-P07 | vtext | 68.739 | curl -s -f -o "data/order_$1.json" "http://localhost:8000/orders/$1" 30 |
| L3-P07 | vkey | 71.539 | enter |
| L3-P07 | hold | 72.257 | 300 |
| L3-P07 | vkey | 72.572 | ctrl+s |
| L3-P07 | hold | 73.253 | 900 |
| L3-P07 | vkey | 74.161 | ctrl+shift+p |
| L3-P07 | hold | 75.131 | 600 |
| L3-P07 | vtext | 75.731 | end of line 30 |
| L3-P07 | hold | 76.824 | 600 |
| L3-P07 | vkey | 77.443 | enter |
| L3-P07 | hold | 78.189 | 600 |
| L3-P07 | vtext | 78.788 | lf 30 |
| L3-P07 | hold | 79.523 | 400 |
| L3-P07 | vkey | 79.941 | enter |
| L3-P07 | hold | 80.649 | 400 |
| L3-P07 | vkey | 81.062 | ctrl+s |
| L3-P07 | hold | 81.749 | 1500 |
| L3-P08 | vhide | 83.265 |  |
| L3-P08 | hold | 83.587 | 300 |
| L3-P08 | clear | 83.901 | B |
| L3-P08 | type | 85.361 | B bash scripts/get_order.sh 1003 35 |
| L3-P08 | hold | 87.705 | 900 |
| L3-P08 | type | 88.607 | B echo $? 35 |
| L3-P08 | hold | 89.876 | 500 |
| L3-P08 | type | 90.381 | B bash scripts/get_order.sh 9999 35 |
| L3-P08 | hold | 92.729 | 900 |
| L3-P08 | type | 93.645 | B echo $? 35 |
| L3-P08 | hold | 94.946 | 500 |
| L3-P08 | type | 95.451 | B ls data 35 |
| L3-P08 | hold | 96.753 | 2600 |
| L3-P09 | vshow | 99.37 |  |
| L3-P09 | hold | 99.899 | 300 |
| L3-P09 | vclick | 100.214 | 500 450 |
| L3-P09 | hold | 100.801 | 200 |
| L3-P09 | vkey | 101.006 | ctrl+end |
| L3-P09 | hold | 101.71 | 400 |
| L3-P09 | vtext | 102.128 | code=$? 30 |
| L3-P09 | vkey | 103.07 | enter |
| L3-P09 | vtext | 103.79 | if [ $code -ne 0 ]; then 30 |
| L3-P09 | vkey | 105.304 | enter |
| L3-P09 | vtext | 106.057 |   echo "STOPPED: curl said $code" 30 |
| L3-P09 | vkey | 107.849 | enter |
| L3-P09 | vtext | 108.584 |   exit $code 30 |
| L3-P09 | vkey | 109.739 | enter |
| L3-P09 | vtext | 110.459 | fi 30 |
| L3-P09 | vkey | 111.192 | enter |
| L3-P09 | vtext | 111.921 | echo "Saved order $1" 30 |
| L3-P09 | vkey | 113.348 | enter |
| L3-P09 | hold | 114.068 | 300 |
| L3-P09 | vkey | 114.379 | ctrl+s |
| L3-P09 | hold | 115.055 | 1200 |
| L3-P10 | vhide | 116.274 |  |
| L3-P10 | hold | 116.62 | 300 |
| L3-P10 | clear | 116.931 | B |
| L3-P10 | type | 118.374 | B bash scripts/get_order.sh 1007 35 |
| L3-P10 | hold | 120.749 | 900 |
| L3-P10 | type | 121.651 | B bash scripts/get_order.sh 9999 35 |
| L3-P10 | hold | 123.994 | 900 |
| L3-P10 | type | 124.912 | B echo $? 35 |
| L3-P10 | hold | 126.212 | 2600 |
| L3-P12 | clear | 128.824 | B |
| L3-P12 | type | 130.262 | B curl -s -f -w "%{http_code}\n" http://localhost:8000/old 35 |
| L3-P12 | hold | 133.827 | 1200 |
| L3-P12 | type | 135.029 | B curl -s -f http://localhost:8000/old | python -m json.tool 35 |
| L3-P12 | hold | 138.675 | 1200 |
| L3-P12 | type | 139.877 | B echo $? 35 |
| L3-P12 | hold | 141.193 | 2600 |
| L3-P14 | clear | 143.808 | B |
| L3-P14 | type | 145.235 | B curl -s -f --retry 3 http://localhost:8000/busy 35 |
| L3-P14 | hold | 148.345 | 4500 |
| L3-P14 | focus | 152.849 | A |
| L3-P14 | hold | 153.262 | 3000 |
| L3-P15 | vshow | 156.271 |  |
| L3-P15 | hold | 156.817 | 300 |
| L3-P15 | vclick | 157.118 | 500 450 |
| L3-P15 | hold | 157.697 | 200 |
| L3-P15 | vkey | 157.901 | ctrl+g |
| L3-P15 | hold | 158.601 | 500 |
| L3-P15 | vtext | 159.1 | 2 30 |
| L3-P15 | vkey | 159.804 | enter |
| L3-P15 | hold | 160.522 | 400 |
| L3-P15 | vkey | 160.926 | home |
| L3-P15 | hold | 161.585 | 200 |
| L3-P15 | vkey | 161.801 | shift+right:10 |
| L3-P15 | hold | 162.842 | 200 |
| L3-P15 | vtext | 163.043 | curl -s -f --max-time 5 --retry 3 30 |
| L3-P15 | hold | 164.832 | 200 |
| L3-P15 | vkey | 165.032 | ctrl+s |
| L3-P15 | hold | 165.779 | 700 |
| L3-P15 | vhide | 166.492 |  |
| L3-P15 | hold | 166.823 | 200 |
| L3-P15 | type | 167.039 | B bash scripts/get_order.sh 1007 35 |
| L3-P15 | hold | 169.416 | 2600 |
| L3-P17 | clear | 172.035 | B |
| L3-P17 | type | 173.47 | B cp scripts/get_order.sh scripts/get_all.sh 35 |
| L3-P17 | hold | 176.37 | 600 |
| L3-P17 | vshow | 176.986 |  |
| L3-P17 | hold | 177.52 | 300 |
| L3-P17 | vclick | 177.82 | 500 450 |
| L3-P17 | hold | 178.385 | 200 |
| L3-P17 | vkey | 178.589 | ctrl+p |
| L3-P17 | hold | 179.382 | 600 |
| L3-P17 | vtext | 179.992 | get_all 30 |
| L3-P17 | hold | 180.882 | 500 |
| L3-P17 | vkey | 181.381 | enter |
| L3-P17 | hold | 182.131 | 1000 |
| L3-P17 | vkey | 183.131 | ctrl+g |
| L3-P17 | hold | 183.819 | 400 |
| L3-P17 | vtext | 184.238 | 2 30 |
| L3-P17 | vkey | 184.945 | enter |
| L3-P17 | hold | 185.678 | 300 |
| L3-P17 | vkey | 186.005 | home |
| L3-P17 | hold | 186.648 | 150 |
| L3-P17 | vkey | 186.806 | shift+end |
| L3-P17 | hold | 187.497 | 150 |
| L3-P17 | vtext | 187.649 | curl -s -f --max-time 5 --retry 3 -o "data/orders.json" "http://localhost:8000/orders" 30 |
| L3-P17 | hold | 191.114 | 300 |
| L3-P17 | vkey | 191.425 | ctrl+g |
| L3-P17 | hold | 192.116 | 400 |
| L3-P17 | vtext | 192.536 | 8 30 |
| L3-P17 | vkey | 193.241 | enter |
| L3-P17 | hold | 193.976 | 300 |
| L3-P17 | vkey | 194.3 | home |
| L3-P17 | hold | 194.944 | 150 |
| L3-P17 | vkey | 195.101 | shift+end |
| L3-P17 | hold | 195.803 | 150 |
| L3-P17 | vtext | 195.953 | echo "Saved all orders" 30 |
| L3-P17 | hold | 197.395 | 250 |
| L3-P17 | vkey | 197.659 | ctrl+s |
| L3-P17 | hold | 198.334 | 800 |
| L3-P17 | vkey | 199.142 | ctrl+w |
| L3-P17 | hold | 199.899 | 500 |
| L3-P17 | vhide | 200.413 |  |
| L3-P17 | hold | 200.77 | 200 |
| L3-P17 | type | 200.975 | B bash scripts/get_all.sh 35 |
| L3-P17 | hold | 203.02 | 1000 |
| L3-P17 | type | 204.033 | B python -m json.tool data/orders.json | grep order_id | /usr/bin/wc -l 35 |
| L3-P17 | hold | 208.215 | 3000 |
| L3-P18 | runpy | 211.23 | camera_api.py |
| L3-P18 | hold | 211.27 | 1500 |
| L3-P18 | clear | 212.774 | B |
| L3-P18 | type | 214.215 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 216.853 | 2500 |
| L3-P18 | vshow | 219.367 |  |
| L3-P18 | hold | 219.9 | 300 |
| L3-P18 | vclick | 220.211 | 500 450 |
| L3-P18 | hold | 220.789 | 300 |
| L3-P18 | vkey | 221.1 | ctrl+g |
| L3-P18 | hold | 221.82 | 500 |
| L3-P18 | vtext | 222.334 | 2 30 |
| L3-P18 | vkey | 223.054 | enter |
| L3-P18 | hold | 223.788 | 400 |
| L3-P18 | vkey | 224.208 | home |
| L3-P18 | hold | 224.882 | 150 |
| L3-P18 | vkey | 225.049 | shift+end |
| L3-P18 | hold | 225.728 | 150 |
| L3-P18 | vtext | 225.887 | curl -s -f --max-time 5 --retry 3 -o "data/order_$1.json" "http://localhost:8000/orders/$1" 30 |
| L3-P18 | hold | 229.659 | 400 |
| L3-P18 | vkey | 230.066 | ctrl+s |
| L3-P18 | hold | 230.756 | 2500 |
| L3-P18 | vkey | 233.257 | ctrl+s |
| L3-P18 | hold | 233.974 | 2000 |
| L3-P18 | vhide | 235.981 |  |
| L3-P18 | hold | 236.32 | 300 |
| L3-P18 | clear | 236.635 | B |
| L3-P18 | type | 238.093 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 240.66 | 5000 |
| L3-P19 | key | 245.671 | A ctrlc |
| L3-P19 | hold | 247.013 | 1500 |
| L3-P19 | type | 248.516 | B bash scripts/get_all.sh 35 |
| L3-P19 | hold | 250.576 | 1200 |
| L3-P19 | type | 251.791 | B echo $? 35 |
| L3-P19 | hold | 253.116 | 700 |
| L3-P19 | type | 253.819 | B ls data 35 |
| L3-P19 | hold | 255.113 | 3000 |
| L3-P01 | fitbox | 258.116 | B 3000 840 |
| L3-P01 | hold | 258.638 | 300 |
| L3-P01 | fitbox | 258.953 | A 120 1680 |
| L3-P01 | hold | 259.478 | 500 |
| L3-P01 | startapi | 259.983 |  |
| L3-P01 | hold | 262.011 | 1200 |
| L3-P01 | clear | 263.214 | A |
| L3-P01 | type | 264.688 | A bash scripts/get_order.sh 1007 35 |
| L3-P01 | hold | 267.05 | 1400 |
| L3-P01 | type | 268.458 | A bash scripts/get_order.sh 9999 35 |
| L3-P01 | hold | 270.816 | 3000 |
