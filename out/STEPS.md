| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P02 | clear | 3.854 | A |
| L3-P02 | type | 5.339 | A python scripts/orders_api.py 35 |
| L3-P02 | hold | 7.621 | 1600 |
| L3-P02 | clear | 9.233 | B |
| L3-P02 | type | 10.69 | B mkdir data 35 |
| L3-P02 | hold | 12.111 | 700 |
| L3-P02 | type | 12.813 | B ls 35 |
| L3-P02 | hold | 13.876 | 2600 |
| L3-P03 | clear | 16.495 | B |
| L3-P03 | type | 17.93 | B curl -s http://localhost:8000/orders/9999 > logs/wrong.txt 35 |
| L3-P03 | hold | 21.528 | 900 |
| L3-P03 | type | 22.445 | B echo $? 35 |
| L3-P03 | hold | 23.746 | 700 |
| L3-P03 | type | 24.457 | B cat logs/wrong.txt 35 |
| L3-P03 | hold | 26.263 | 4000 |
| L3-P05 | clear | 30.28 | B |
| L3-P05 | type | 31.724 | B curl -s -o logs/try.txt -w "%{http_code}\n" http://localhost:8000/orders/9999 35 |
| L3-P05 | hold | 36.208 | 1400 |
| L3-P05 | type | 37.609 | B echo $? 35 |
| L3-P05 | hold | 38.901 | 3000 |
| L3-P06 | clear | 41.907 | B |
| L3-P06 | type | 43.351 | B curl -s -f -o data/order_9999.json http://localhost:8000/orders/9999 35 |
| L3-P06 | hold | 47.472 | 900 |
| L3-P06 | type | 48.373 | B echo $? 35 |
| L3-P06 | hold | 49.642 | 700 |
| L3-P06 | type | 50.352 | B ls data 35 |
| L3-P06 | hold | 51.651 | 3000 |
| L3-P07 | mkfile | 54.658 | C:\course\03\scripts\get_order.sh |
| L3-P07 | launchV | 54.661 | C:\course\03 |
| L3-P07 | hold | 59.442 | 2500 |
| L3-P07 | vkey | 61.943 | ctrl+p |
| L3-P07 | hold | 62.714 | 700 |
| L3-P07 | vtext | 63.415 | get_order 30 |
| L3-P07 | hold | 64.38 | 600 |
| L3-P07 | vkey | 64.98 | enter |
| L3-P07 | hold | 65.725 | 1200 |
| L3-P07 | vtext | 66.927 | #!/usr/bin/env bash 30 |
| L3-P07 | vkey | 68.228 | enter |
| L3-P07 | vtext | 68.971 | curl -s -f -o "data/order_$1.json" "http://localhost:8000/orders/$1" 30 |
| L3-P07 | vkey | 71.774 | enter |
| L3-P07 | hold | 72.495 | 300 |
| L3-P07 | vkey | 72.805 | ctrl+s |
| L3-P07 | hold | 73.515 | 900 |
| L3-P07 | vkey | 74.43 | ctrl+shift+p |
| L3-P07 | hold | 75.399 | 600 |
| L3-P07 | vtext | 76 | end of line 30 |
| L3-P07 | hold | 77.089 | 600 |
| L3-P07 | vkey | 77.698 | enter |
| L3-P07 | hold | 78.418 | 600 |
| L3-P07 | vtext | 79.026 | lf 30 |
| L3-P07 | hold | 79.775 | 400 |
| L3-P07 | vkey | 80.182 | enter |
| L3-P07 | hold | 80.919 | 400 |
| L3-P07 | vkey | 81.337 | ctrl+s |
| L3-P07 | hold | 82.018 | 1500 |
| L3-P08 | vhide | 83.524 |  |
| L3-P08 | hold | 83.855 | 300 |
| L3-P08 | clear | 84.17 | B |
| L3-P08 | type | 85.614 | B bash scripts/get_order.sh 1003 35 |
| L3-P08 | hold | 88.005 | 900 |
| L3-P08 | type | 88.92 | B echo $? 35 |
| L3-P08 | hold | 90.223 | 500 |
| L3-P08 | type | 90.728 | B bash scripts/get_order.sh 9999 35 |
| L3-P08 | hold | 93.104 | 900 |
| L3-P08 | type | 94.02 | B echo $? 35 |
| L3-P08 | hold | 95.326 | 500 |
| L3-P08 | type | 95.826 | B ls data 35 |
| L3-P08 | hold | 97.141 | 2600 |
| L3-P09 | vshow | 99.766 |  |
| L3-P09 | hold | 100.289 | 300 |
| L3-P09 | vclick | 100.594 | 500 450 |
| L3-P09 | hold | 101.197 | 200 |
| L3-P09 | vkey | 101.402 | ctrl+end |
| L3-P09 | hold | 102.134 | 400 |
| L3-P09 | vtext | 102.537 | code=$? 30 |
| L3-P09 | vkey | 103.467 | enter |
| L3-P09 | vtext | 104.183 | if [ $code -ne 0 ]; then 30 |
| L3-P09 | vkey | 105.67 | enter |
| L3-P09 | vtext | 106.386 |   echo "STOPPED: curl said $code" 30 |
| L3-P09 | vkey | 108.227 | enter |
| L3-P09 | vtext | 108.946 |   exit $code 30 |
| L3-P09 | vkey | 110.008 | enter |
| L3-P09 | vtext | 110.728 | fi 30 |
| L3-P09 | vkey | 111.477 | enter |
| L3-P09 | vtext | 112.196 | echo "Saved order $1" 30 |
| L3-P09 | vkey | 113.601 | enter |
| L3-P09 | hold | 114.322 | 300 |
| L3-P09 | vkey | 114.632 | ctrl+s |
| L3-P09 | hold | 115.323 | 1200 |
| L3-P10 | vhide | 116.542 |  |
| L3-P10 | hold | 116.902 | 300 |
| L3-P10 | clear | 117.216 | B |
| L3-P10 | type | 118.675 | B bash scripts/get_order.sh 1007 35 |
| L3-P10 | hold | 121.021 | 900 |
| L3-P10 | type | 121.922 | B bash scripts/get_order.sh 9999 35 |
| L3-P10 | hold | 124.299 | 900 |
| L3-P10 | type | 125.216 | B echo $? 35 |
| L3-P10 | hold | 126.532 | 2600 |
| L3-P12 | clear | 129.146 | B |
| L3-P12 | type | 130.586 | B curl -s -f -w "%{http_code}\n" http://localhost:8000/old 35 |
| L3-P12 | hold | 134.119 | 1200 |
| L3-P12 | type | 135.337 | B curl -s -f http://localhost:8000/old | python -m json.tool 35 |
| L3-P12 | hold | 138.948 | 1200 |
| L3-P12 | type | 140.151 | B echo $? 35 |
| L3-P12 | hold | 141.436 | 2600 |
| L3-P14 | clear | 144.05 | B |
| L3-P14 | type | 145.486 | B curl -s -f --retry 3 http://localhost:8000/busy 35 |
| L3-P14 | hold | 148.612 | 4500 |
| L3-P14 | focus | 153.118 | A |
| L3-P14 | hold | 153.532 | 3000 |
| L3-P15 | vshow | 156.544 |  |
| L3-P15 | hold | 157.074 | 300 |
| L3-P15 | vclick | 157.385 | 500 450 |
| L3-P15 | hold | 157.984 | 200 |
| L3-P15 | vkey | 158.189 | ctrl+g |
| L3-P15 | hold | 158.901 | 500 |
| L3-P15 | vtext | 159.417 | 2 30 |
| L3-P15 | vkey | 160.123 | enter |
| L3-P15 | hold | 160.854 | 400 |
| L3-P15 | vkey | 161.259 | home |
| L3-P15 | hold | 161.918 | 200 |
| L3-P15 | vkey | 162.133 | shift+right:10 |
| L3-P15 | hold | 163.151 | 200 |
| L3-P15 | vtext | 163.355 | curl -s -f --max-time 5 --retry 3 30 |
| L3-P15 | hold | 165.137 | 200 |
| L3-P15 | vkey | 165.349 | ctrl+s |
| L3-P15 | hold | 166.041 | 700 |
| L3-P15 | vhide | 166.75 |  |
| L3-P15 | hold | 167.105 | 200 |
| L3-P15 | type | 167.31 | B bash scripts/get_order.sh 1007 35 |
| L3-P15 | hold | 169.644 | 2600 |
| L3-P17 | clear | 172.258 | B |
| L3-P17 | type | 173.692 | B cp scripts/get_order.sh scripts/get_all.sh 35 |
| L3-P17 | hold | 176.598 | 600 |
| L3-P17 | vshow | 177.198 |  |
| L3-P17 | hold | 177.742 | 300 |
| L3-P17 | vclick | 178.042 | 500 450 |
| L3-P17 | hold | 178.607 | 200 |
| L3-P17 | vkey | 178.811 | ctrl+p |
| L3-P17 | hold | 179.606 | 600 |
| L3-P17 | vtext | 180.216 | get_all 30 |
| L3-P17 | hold | 181.105 | 500 |
| L3-P17 | vkey | 181.619 | enter |
| L3-P17 | hold | 182.353 | 1000 |
| L3-P17 | vkey | 183.352 | ctrl+g |
| L3-P17 | hold | 184.042 | 400 |
| L3-P17 | vtext | 184.462 | 2 30 |
| L3-P17 | vkey | 185.153 | enter |
| L3-P17 | hold | 185.887 | 300 |
| L3-P17 | vkey | 186.199 | home |
| L3-P17 | hold | 186.855 | 150 |
| L3-P17 | vkey | 187.004 | shift+end |
| L3-P17 | hold | 187.707 | 150 |
| L3-P17 | vtext | 187.856 | curl -s -f --max-time 5 --retry 3 -o "data/orders.json" "http://localhost:8000/orders" 30 |
| L3-P17 | hold | 191.352 | 300 |
| L3-P17 | vkey | 191.664 | ctrl+g |
| L3-P17 | hold | 192.354 | 400 |
| L3-P17 | vtext | 192.774 | 8 30 |
| L3-P17 | vkey | 193.48 | enter |
| L3-P17 | hold | 194.2 | 300 |
| L3-P17 | vkey | 194.513 | home |
| L3-P17 | hold | 195.167 | 150 |
| L3-P17 | vkey | 195.323 | shift+end |
| L3-P17 | hold | 196.011 | 150 |
| L3-P17 | vtext | 196.172 | echo "Saved all orders" 30 |
| L3-P17 | hold | 197.606 | 250 |
| L3-P17 | vkey | 197.866 | ctrl+s |
| L3-P17 | hold | 198.541 | 800 |
| L3-P17 | vkey | 199.341 | ctrl+w |
| L3-P17 | hold | 200.104 | 500 |
| L3-P17 | vhide | 200.605 |  |
| L3-P17 | hold | 200.964 | 200 |
| L3-P17 | type | 201.169 | B bash scripts/get_all.sh 35 |
| L3-P17 | hold | 203.229 | 1000 |
| L3-P17 | type | 204.23 | B python -m json.tool data/orders.json | grep order_id | wc -l 35 |
| L3-P17 | hold | 207.937 | 2500 |
| L3-P18 | runpy | 210.457 | camera_api.py |
| L3-P18 | hold | 210.493 | 1500 |
| L3-P18 | clear | 212.006 | B |
| L3-P18 | type | 213.437 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 216.098 | 2500 |
| L3-P18 | vshow | 218.612 |  |
| L3-P18 | hold | 219.154 | 300 |
| L3-P18 | vclick | 219.466 | 500 450 |
| L3-P18 | hold | 220.028 | 300 |
| L3-P18 | vkey | 220.339 | ctrl+g |
| L3-P18 | hold | 221.075 | 500 |
| L3-P18 | vtext | 221.588 | 2 30 |
| L3-P18 | vkey | 222.308 | enter |
| L3-P18 | hold | 223.028 | 400 |
| L3-P18 | vkey | 223.437 | home |
| L3-P18 | hold | 224.09 | 150 |
| L3-P18 | vkey | 224.246 | shift+end |
| L3-P18 | hold | 224.948 | 150 |
| L3-P18 | vtext | 225.098 | curl -s -f --max-time 5 --retry 3 -o "data/order_$1.json" "http://localhost:8000/orders/$1" 30 |
| L3-P18 | hold | 228.742 | 400 |
| L3-P18 | vkey | 229.142 | ctrl+s |
| L3-P18 | hold | 229.856 | 2500 |
| L3-P18 | vkey | 232.355 | ctrl+s |
| L3-P18 | hold | 233.056 | 2000 |
| L3-P18 | vhide | 235.055 |  |
| L3-P18 | hold | 235.387 | 300 |
| L3-P18 | clear | 235.702 | B |
| L3-P18 | type | 237.163 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 239.768 | 5000 |
| L3-P19 | key | 244.783 | A ctrlc |
| L3-P19 | hold | 246.127 | 1500 |
| L3-P19 | type | 247.631 | B bash scripts/get_all.sh 35 |
| L3-P19 | hold | 249.689 | 1200 |
| L3-P19 | type | 250.89 | B echo $? 35 |
| L3-P19 | hold | 252.192 | 700 |
| L3-P19 | type | 252.904 | B ls data 35 |
| L3-P19 | hold | 254.22 | 3000 |
| L3-P01 | fitbox | 257.23 | B 3000 840 |
| L3-P01 | hold | 257.751 | 300 |
| L3-P01 | fitbox | 258.067 | A 120 1680 |
| L3-P01 | hold | 258.576 | 500 |
| L3-P01 | startapi | 259.08 |  |
| L3-P01 | hold | 261.127 | 1200 |
| L3-P01 | clear | 262.329 | A |
| L3-P01 | type | 263.803 | A bash scripts/get_order.sh 1007 35 |
| L3-P01 | hold | 266.181 | 1400 |
| L3-P01 | type | 267.59 | A bash scripts/get_order.sh 9999 35 |
| L3-P01 | hold | 269.926 | 3000 |
