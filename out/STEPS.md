| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P02 | clear | 3.869 | A |
| L3-P02 | type | 5.321 | A python scripts/orders_api.py 35 |
| L3-P02 | hold | 7.561 | 1600 |
| L3-P02 | clear | 9.17 | B |
| L3-P02 | type | 10.601 | B mkdir data 35 |
| L3-P02 | hold | 12.044 | 700 |
| L3-P02 | type | 12.757 | B ls 35 |
| L3-P02 | hold | 13.839 | 2600 |
| L3-P03 | clear | 16.45 | B |
| L3-P03 | type | 17.875 | B curl -s http://localhost:8000/orders/9999 > logs/wrong.txt 35 |
| L3-P03 | hold | 21.547 | 900 |
| L3-P03 | type | 22.447 | B echo $? 35 |
| L3-P03 | hold | 23.765 | 700 |
| L3-P03 | type | 24.476 | B cat logs/wrong.txt 35 |
| L3-P03 | hold | 26.298 | 4000 |
| L3-P05 | clear | 30.315 | B |
| L3-P05 | type | 31.758 | B curl -s -o logs/try.txt -w "%{http_code}\n" http://localhost:8000/orders/9999 35 |
| L3-P05 | hold | 36.305 | 1400 |
| L3-P05 | type | 37.712 | B echo $? 35 |
| L3-P05 | hold | 38.997 | 3000 |
| L3-P06 | clear | 42.006 | B |
| L3-P06 | type | 43.443 | B curl -s -f -o data/order_9999.json http://localhost:8000/orders/9999 35 |
| L3-P06 | hold | 47.499 | 900 |
| L3-P06 | type | 48.399 | B echo $? 35 |
| L3-P06 | hold | 49.716 | 700 |
| L3-P06 | type | 50.422 | B ls data 35 |
| L3-P06 | hold | 51.694 | 3000 |
| L3-P07 | mkfile | 54.705 | C:\course\03\scripts\get_order.sh |
| L3-P07 | launchV | 54.707 | C:\course\03 |
| L3-P07 | hold | 59.279 | 2500 |
| L3-P07 | vkey | 61.781 | ctrl+p |
| L3-P07 | hold | 62.565 | 700 |
| L3-P07 | vtext | 63.267 | get_order 30 |
| L3-P07 | hold | 64.238 | 600 |
| L3-P07 | vkey | 64.845 | enter |
| L3-P07 | hold | 65.578 | 1200 |
| L3-P07 | vtext | 66.788 | #!/usr/bin/env bash 30 |
| L3-P07 | vkey | 68.084 | enter |
| L3-P07 | vtext | 68.801 | curl -s -f -o "data/order_$1.json" "http://localhost:8000/orders/$1" 30 |
| L3-P07 | vkey | 71.618 | enter |
| L3-P07 | hold | 72.335 | 300 |
| L3-P07 | vkey | 72.646 | ctrl+s |
| L3-P07 | hold | 73.347 | 900 |
| L3-P07 | vkey | 74.254 | ctrl+shift+p |
| L3-P07 | hold | 75.24 | 600 |
| L3-P07 | vtext | 75.854 | end of line 30 |
| L3-P07 | hold | 76.959 | 600 |
| L3-P07 | vkey | 77.571 | enter |
| L3-P07 | hold | 78.304 | 600 |
| L3-P07 | vtext | 78.918 | lf 30 |
| L3-P07 | hold | 79.662 | 400 |
| L3-P07 | vkey | 80.081 | enter |
| L3-P07 | hold | 80.788 | 400 |
| L3-P07 | vkey | 81.207 | ctrl+s |
| L3-P07 | hold | 81.901 | 1500 |
| L3-P08 | vhide | 83.409 |  |
| L3-P08 | hold | 83.757 | 300 |
| L3-P08 | clear | 84.071 | B |
| L3-P08 | type | 85.53 | B bash scripts/get_order.sh 1003 35 |
| L3-P08 | hold | 87.827 | 900 |
| L3-P08 | type | 88.735 | B echo $? 35 |
| L3-P08 | hold | 90.044 | 500 |
| L3-P08 | type | 90.55 | B bash scripts/get_order.sh 9999 35 |
| L3-P08 | hold | 92.944 | 900 |
| L3-P08 | type | 93.861 | B echo $? 35 |
| L3-P08 | hold | 95.136 | 500 |
| L3-P08 | type | 95.651 | B ls data 35 |
| L3-P08 | hold | 96.934 | 2600 |
| L3-P09 | vshow | 99.552 |  |
| L3-P09 | hold | 100.088 | 300 |
| L3-P09 | vclick | 100.401 | 500 450 |
| L3-P09 | hold | 100.964 | 200 |
| L3-P09 | vkey | 101.178 | ctrl+end |
| L3-P09 | hold | 101.895 | 400 |
| L3-P09 | vtext | 102.298 | code=$? 30 |
| L3-P09 | vkey | 103.257 | enter |
| L3-P09 | vtext | 103.991 | if [ $code -ne 0 ]; then 30 |
| L3-P09 | vkey | 105.492 | enter |
| L3-P09 | vtext | 106.225 |   echo "STOPPED: curl said $code" 30 |
| L3-P09 | vkey | 108.02 | enter |
| L3-P09 | vtext | 108.739 |   exit $code 30 |
| L3-P09 | vkey | 109.827 | enter |
| L3-P09 | vtext | 110.551 | fi 30 |
| L3-P09 | vkey | 111.298 | enter |
| L3-P09 | vtext | 112.004 | echo "Saved order $1" 30 |
| L3-P09 | vkey | 113.489 | enter |
| L3-P09 | hold | 114.224 | 300 |
| L3-P09 | vkey | 114.55 | ctrl+s |
| L3-P09 | hold | 115.241 | 1200 |
| L3-P10 | vhide | 116.462 |  |
| L3-P10 | hold | 116.801 | 300 |
| L3-P10 | clear | 117.1 | B |
| L3-P10 | type | 118.542 | B bash scripts/get_order.sh 1007 35 |
| L3-P10 | hold | 120.917 | 900 |
| L3-P10 | type | 121.818 | B bash scripts/get_order.sh 9999 35 |
| L3-P10 | hold | 124.195 | 900 |
| L3-P10 | type | 125.112 | B echo $? 35 |
| L3-P10 | hold | 126.429 | 2600 |
| L3-P12 | clear | 129.043 | B |
| L3-P12 | type | 130.484 | B curl -s -f -w "%{http_code}\n" http://localhost:8000/old 35 |
| L3-P12 | hold | 134.028 | 1200 |
| L3-P12 | type | 135.231 | B curl -s -f http://localhost:8000/old | python -m json.tool 35 |
| L3-P12 | hold | 138.862 | 1200 |
| L3-P12 | type | 140.065 | B echo $? 35 |
| L3-P12 | hold | 141.38 | 2600 |
| L3-P14 | clear | 143.996 | B |
| L3-P14 | type | 145.434 | B curl -s -f --retry 3 http://localhost:8000/busy 35 |
| L3-P14 | hold | 148.584 | 4500 |
| L3-P14 | focus | 153.093 | A |
| L3-P14 | hold | 153.509 | 3000 |
| L3-P15 | vshow | 156.516 |  |
| L3-P15 | hold | 157.066 | 300 |
| L3-P15 | vclick | 157.367 | 500 450 |
| L3-P15 | hold | 157.946 | 200 |
| L3-P15 | vkey | 158.151 | ctrl+g |
| L3-P15 | hold | 158.866 | 500 |
| L3-P15 | vtext | 159.381 | 2 30 |
| L3-P15 | vkey | 160.099 | enter |
| L3-P15 | hold | 160.819 | 400 |
| L3-P15 | vkey | 161.238 | home |
| L3-P15 | hold | 161.913 | 200 |
| L3-P15 | vkey | 162.128 | shift+right:10 |
| L3-P15 | hold | 163.146 | 200 |
| L3-P15 | vtext | 163.345 | curl -s -f --max-time 5 --retry 3 30 |
| L3-P15 | hold | 165.145 | 200 |
| L3-P15 | vkey | 165.36 | ctrl+s |
| L3-P15 | hold | 166.039 | 700 |
| L3-P15 | vhide | 166.74 |  |
| L3-P15 | hold | 167.083 | 200 |
| L3-P15 | type | 167.288 | B bash scripts/get_order.sh 1007 35 |
| L3-P15 | hold | 169.651 | 2600 |
| L3-P17 | clear | 172.269 | B |
| L3-P17 | type | 173.692 | B cp scripts/get_order.sh scripts/get_all.sh 35 |
| L3-P17 | hold | 176.633 | 600 |
| L3-P17 | vshow | 177.249 |  |
| L3-P17 | hold | 177.799 | 300 |
| L3-P17 | vclick | 178.1 | 500 450 |
| L3-P17 | hold | 178.702 | 200 |
| L3-P17 | vkey | 178.907 | ctrl+p |
| L3-P17 | hold | 179.695 | 600 |
| L3-P17 | vtext | 180.303 | get_all 30 |
| L3-P17 | hold | 181.193 | 500 |
| L3-P17 | vkey | 181.707 | enter |
| L3-P17 | hold | 182.427 | 1000 |
| L3-P17 | vkey | 183.428 | ctrl+g |
| L3-P17 | hold | 184.129 | 400 |
| L3-P17 | vtext | 184.537 | 2 30 |
| L3-P17 | vkey | 185.242 | enter |
| L3-P17 | hold | 185.977 | 300 |
| L3-P17 | vkey | 186.3 | home |
| L3-P17 | hold | 186.941 | 150 |
| L3-P17 | vkey | 187.09 | shift+end |
| L3-P17 | hold | 187.772 | 150 |
| L3-P17 | vtext | 187.931 | curl -s -f --max-time 5 --retry 3 -o "data/orders.json" "http://localhost:8000/orders" 30 |
| L3-P17 | hold | 191.442 | 300 |
| L3-P17 | vkey | 191.752 | ctrl+g |
| L3-P17 | hold | 192.444 | 400 |
| L3-P17 | vtext | 192.849 | 8 30 |
| L3-P17 | vkey | 193.568 | enter |
| L3-P17 | hold | 194.288 | 300 |
| L3-P17 | vkey | 194.612 | home |
| L3-P17 | hold | 195.255 | 150 |
| L3-P17 | vkey | 195.413 | shift+end |
| L3-P17 | hold | 196.115 | 150 |
| L3-P17 | vtext | 196.275 | echo "Saved all orders" 30 |
| L3-P17 | hold | 197.71 | 250 |
| L3-P17 | vkey | 197.97 | ctrl+s |
| L3-P17 | hold | 198.645 | 800 |
| L3-P17 | vkey | 199.454 | ctrl+w |
| L3-P17 | hold | 200.208 | 500 |
| L3-P17 | vhide | 200.71 |  |
| L3-P17 | hold | 201.053 | 200 |
| L3-P17 | type | 201.257 | B bash scripts/get_all.sh 35 |
| L3-P17 | hold | 203.335 | 1000 |
| L3-P17 | type | 204.347 | B python -m json.tool data/orders.json | grep order_id | wc -l 35 |
| L3-P17 | hold | 208.084 | 2500 |
| L3-P18 | runpy | 210.605 | camera_api.py |
| L3-P18 | hold | 210.652 | 1500 |
| L3-P18 | clear | 212.166 | B |
| L3-P18 | type | 213.608 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 216.222 | 2500 |
| L3-P18 | vshow | 218.724 |  |
| L3-P18 | hold | 219.284 | 300 |
| L3-P18 | vclick | 219.586 | 500 450 |
| L3-P18 | hold | 220.175 | 300 |
| L3-P18 | vkey | 220.491 | ctrl+g |
| L3-P18 | hold | 221.21 | 500 |
| L3-P18 | vtext | 221.711 | 2 30 |
| L3-P18 | vkey | 222.428 | enter |
| L3-P18 | hold | 223.163 | 400 |
| L3-P18 | vkey | 223.583 | home |
| L3-P18 | hold | 224.241 | 150 |
| L3-P18 | vkey | 224.408 | shift+end |
| L3-P18 | hold | 225.1 | 150 |
| L3-P18 | vtext | 225.267 | curl -s -f --max-time 5 --retry 3 -o "data/order_$1.json" "http://localhost:8000/orders/$1" 30 |
| L3-P18 | hold | 228.974 | 400 |
| L3-P18 | vkey | 229.381 | ctrl+s |
| L3-P18 | hold | 230.085 | 2500 |
| L3-P18 | vkey | 232.586 | ctrl+s |
| L3-P18 | hold | 233.287 | 2000 |
| L3-P18 | vhide | 235.301 |  |
| L3-P18 | hold | 235.631 | 300 |
| L3-P18 | clear | 235.946 | B |
| L3-P18 | type | 237.402 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 240.019 | 5000 |
| L3-P19 | key | 245.032 | A ctrlc |
| L3-P19 | hold | 246.373 | 1500 |
| L3-P19 | type | 247.876 | B bash scripts/get_all.sh 35 |
| L3-P19 | hold | 249.922 | 1200 |
| L3-P19 | type | 251.123 | B echo $? 35 |
| L3-P19 | hold | 252.405 | 700 |
| L3-P19 | type | 253.118 | B ls data 35 |
| L3-P19 | hold | 254.402 | 3000 |
| L3-P01 | fitbox | 257.412 | B 3000 840 |
| L3-P01 | hold | 257.934 | 300 |
| L3-P01 | fitbox | 258.248 | A 120 1680 |
| L3-P01 | hold | 258.772 | 500 |
| L3-P01 | startapi | 259.278 |  |
| L3-P01 | hold | 261.324 | 1200 |
| L3-P01 | clear | 262.526 | A |
| L3-P01 | type | 263.998 | A bash scripts/get_order.sh 1007 35 |
| L3-P01 | hold | 266.359 | 1400 |
| L3-P01 | type | 267.764 | A bash scripts/get_order.sh 9999 35 |
| L3-P01 | hold | 270.125 | 3000 |
