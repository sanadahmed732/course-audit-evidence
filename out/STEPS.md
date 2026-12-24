| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P02 | clear | 3.831 | A |
| L3-P02 | type | 5.295 | A python scripts/orders_api.py 35 |
| L3-P02 | hold | 7.562 | 1600 |
| L3-P02 | clear | 9.171 | B |
| L3-P02 | type | 10.614 | B mkdir data 35 |
| L3-P02 | hold | 12.05 | 700 |
| L3-P02 | type | 12.762 | B ls 35 |
| L3-P02 | hold | 13.823 | 2600 |
| L3-P03 | clear | 16.445 | B |
| L3-P03 | type | 17.861 | B curl -s http://localhost:8000/orders/9999 > logs/wrong.txt 35 |
| L3-P03 | hold | 21.536 | 900 |
| L3-P03 | type | 22.439 | B echo $? 35 |
| L3-P03 | hold | 23.738 | 700 |
| L3-P03 | type | 24.45 | B cat logs/wrong.txt 35 |
| L3-P03 | hold | 26.224 | 4000 |
| L3-P05 | clear | 30.253 | B |
| L3-P05 | type | 31.7 | B curl -s -o logs/try.txt -w "%{http_code}\n" http://localhost:8000/orders/9999 35 |
| L3-P05 | hold | 36.23 | 1400 |
| L3-P05 | type | 37.632 | B echo $? 35 |
| L3-P05 | hold | 38.945 | 3000 |
| L3-P06 | clear | 41.962 | B |
| L3-P06 | type | 43.392 | B curl -s -f -o data/order_9999.json http://localhost:8000/orders/9999 35 |
| L3-P06 | hold | 47.535 | 900 |
| L3-P06 | type | 48.448 | B echo $? 35 |
| L3-P06 | hold | 49.744 | 700 |
| L3-P06 | type | 50.454 | B ls data 35 |
| L3-P06 | hold | 51.768 | 3000 |
| L3-P07 | mkfile | 54.772 | C:\course\03\scripts\get_order.sh |
| L3-P07 | launchV | 54.775 | C:\course\03 |
| L3-P07 | hold | 58.984 | 2500 |
| L3-P07 | vkey | 61.485 | ctrl+p |
| L3-P07 | hold | 62.287 | 700 |
| L3-P07 | vtext | 62.996 | get_order 30 |
| L3-P07 | hold | 63.953 | 600 |
| L3-P07 | vkey | 64.575 | enter |
| L3-P07 | hold | 65.312 | 1200 |
| L3-P07 | vtext | 66.529 | #!/usr/bin/env bash 30 |
| L3-P07 | vkey | 67.922 | enter |
| L3-P07 | vtext | 68.654 | curl -s -f -o "data/order_$1.json" "http://localhost:8000/orders/$1" 30 |
| L3-P07 | vkey | 71.438 | enter |
| L3-P07 | hold | 72.172 | 300 |
| L3-P07 | vkey | 72.484 | ctrl+s |
| L3-P07 | hold | 73.185 | 900 |
| L3-P07 | vkey | 74.093 | ctrl+shift+p |
| L3-P07 | hold | 75.062 | 600 |
| L3-P07 | vtext | 75.671 | end of line 30 |
| L3-P07 | hold | 76.767 | 600 |
| L3-P07 | vkey | 77.384 | enter |
| L3-P07 | hold | 78.111 | 600 |
| L3-P07 | vtext | 78.719 | lf 30 |
| L3-P07 | hold | 79.457 | 400 |
| L3-P07 | vkey | 79.872 | enter |
| L3-P07 | hold | 80.58 | 400 |
| L3-P07 | vkey | 80.983 | ctrl+s |
| L3-P07 | hold | 81.676 | 1500 |
| L3-P08 | vhide | 83.196 |  |
| L3-P08 | hold | 83.566 | 300 |
| L3-P08 | clear | 83.877 | B |
| L3-P08 | type | 85.333 | B bash scripts/get_order.sh 1003 35 |
| L3-P08 | hold | 87.707 | 900 |
| L3-P08 | type | 88.61 | B echo $? 35 |
| L3-P08 | hold | 89.921 | 500 |
| L3-P08 | type | 90.426 | B bash scripts/get_order.sh 9999 35 |
| L3-P08 | hold | 92.779 | 900 |
| L3-P08 | type | 93.681 | B echo $? 35 |
| L3-P08 | hold | 94.977 | 500 |
| L3-P08 | type | 95.48 | B ls data 35 |
| L3-P08 | hold | 96.766 | 2600 |
| L3-P09 | vshow | 99.391 |  |
| L3-P09 | hold | 99.931 | 300 |
| L3-P09 | vclick | 100.245 | 500 450 |
| L3-P09 | hold | 100.816 | 200 |
| L3-P09 | vkey | 101.015 | ctrl+end |
| L3-P09 | hold | 101.734 | 400 |
| L3-P09 | vtext | 102.152 | code=$? 30 |
| L3-P09 | vkey | 103.111 | enter |
| L3-P09 | vtext | 103.83 | if [ $code -ne 0 ]; then 30 |
| L3-P09 | vkey | 105.36 | enter |
| L3-P09 | vtext | 106.087 |   echo "STOPPED: curl said $code" 30 |
| L3-P09 | vkey | 107.84 | enter |
| L3-P09 | vtext | 108.56 |   exit $code 30 |
| L3-P09 | vkey | 109.608 | enter |
| L3-P09 | vtext | 110.342 | fi 30 |
| L3-P09 | vkey | 111.075 | enter |
| L3-P09 | vtext | 111.796 | echo "Saved order $1" 30 |
| L3-P09 | vkey | 113.216 | enter |
| L3-P09 | hold | 113.936 | 300 |
| L3-P09 | vkey | 114.248 | ctrl+s |
| L3-P09 | hold | 114.951 | 1200 |
| L3-P10 | vhide | 116.161 |  |
| L3-P10 | hold | 116.499 | 300 |
| L3-P10 | clear | 116.814 | B |
| L3-P10 | type | 118.255 | B bash scripts/get_order.sh 1007 35 |
| L3-P10 | hold | 120.626 | 900 |
| L3-P10 | type | 121.542 | B bash scripts/get_order.sh 9999 35 |
| L3-P10 | hold | 123.874 | 900 |
| L3-P10 | type | 124.792 | B echo $? 35 |
| L3-P10 | hold | 126.091 | 2600 |
| L3-P12 | clear | 128.701 | B |
| L3-P12 | type | 130.131 | B curl -s -f -w "%{http_code}\n" http://localhost:8000/old 35 |
| L3-P12 | hold | 133.717 | 1200 |
| L3-P12 | type | 134.934 | B curl -s -f http://localhost:8000/old | python -m json.tool 35 |
| L3-P12 | hold | 138.583 | 1200 |
| L3-P12 | type | 139.784 | B echo $? 35 |
| L3-P12 | hold | 141.115 | 2600 |
| L3-P14 | clear | 143.731 | B |
| L3-P14 | type | 145.159 | B curl -s -f --retry 3 http://localhost:8000/busy 35 |
| L3-P14 | hold | 147.841 | 4500 |
| L3-P14 | focus | 152.34 | A |
| L3-P14 | hold | 152.766 | 3000 |
| L3-P15 | vshow | 155.782 |  |
| L3-P15 | hold | 156.314 | 300 |
| L3-P15 | vclick | 156.625 | 500 450 |
| L3-P15 | hold | 157.225 | 200 |
| L3-P15 | vkey | 157.428 | ctrl+g |
| L3-P15 | hold | 158.157 | 500 |
| L3-P15 | vtext | 158.656 | 2 30 |
| L3-P15 | vkey | 159.375 | enter |
| L3-P15 | hold | 160.109 | 400 |
| L3-P15 | vkey | 160.528 | home |
| L3-P15 | hold | 161.176 | 200 |
| L3-P15 | vkey | 161.389 | shift+right:10 |
| L3-P15 | hold | 162.436 | 200 |
| L3-P15 | vtext | 162.64 | curl -s -f --max-time 5 --retry 3 30 |
| L3-P15 | hold | 164.511 | 200 |
| L3-P15 | vkey | 164.71 | ctrl+s |
| L3-P15 | hold | 165.404 | 700 |
| L3-P15 | vhide | 166.122 |  |
| L3-P15 | hold | 166.484 | 200 |
| L3-P15 | type | 166.688 | B bash scripts/get_order.sh 1007 35 |
| L3-P15 | hold | 169.098 | 2600 |
| L3-P17 | clear | 171.711 | B |
| L3-P17 | type | 173.124 | B cp scripts/get_order.sh scripts/get_all.sh 35 |
| L3-P17 | hold | 176.018 | 600 |
| L3-P17 | vshow | 176.632 |  |
| L3-P17 | hold | 177.141 | 300 |
| L3-P17 | vclick | 177.454 | 500 450 |
| L3-P17 | hold | 178.046 | 200 |
| L3-P17 | vkey | 178.248 | ctrl+p |
| L3-P17 | hold | 179.044 | 600 |
| L3-P17 | vtext | 179.655 | get_all 30 |
| L3-P17 | hold | 180.547 | 500 |
| L3-P17 | vkey | 181.061 | enter |
| L3-P17 | hold | 181.829 | 1000 |
| L3-P17 | vkey | 182.838 | ctrl+g |
| L3-P17 | hold | 183.532 | 400 |
| L3-P17 | vtext | 183.95 | 2 30 |
| L3-P17 | vkey | 184.644 | enter |
| L3-P17 | hold | 185.372 | 300 |
| L3-P17 | vkey | 185.683 | home |
| L3-P17 | hold | 186.327 | 150 |
| L3-P17 | vkey | 186.484 | shift+end |
| L3-P17 | hold | 187.186 | 150 |
| L3-P17 | vtext | 187.336 | curl -s -f --max-time 5 --retry 3 -o "data/orders.json" "http://localhost:8000/orders" 30 |
| L3-P17 | hold | 190.846 | 300 |
| L3-P17 | vkey | 191.168 | ctrl+g |
| L3-P17 | hold | 191.855 | 400 |
| L3-P17 | vtext | 192.263 | 8 30 |
| L3-P17 | vkey | 192.983 | enter |
| L3-P17 | hold | 193.702 | 300 |
| L3-P17 | vkey | 194.027 | home |
| L3-P17 | hold | 194.661 | 150 |
| L3-P17 | vkey | 194.812 | shift+end |
| L3-P17 | hold | 195.514 | 150 |
| L3-P17 | vtext | 195.665 | echo "Saved all orders" 30 |
| L3-P17 | hold | 197.137 | 250 |
| L3-P17 | vkey | 197.392 | ctrl+s |
| L3-P17 | hold | 198.084 | 800 |
| L3-P17 | vkey | 198.9 | ctrl+w |
| L3-P17 | hold | 199.654 | 500 |
| L3-P17 | vhide | 200.156 |  |
| L3-P17 | hold | 200.498 | 200 |
| L3-P17 | type | 200.716 | B bash scripts/get_all.sh 35 |
| L3-P17 | hold | 202.79 | 1000 |
| L3-P17 | type | 203.8 | B python -m json.tool data/orders.json | grep order_id | wc -l 35 |
| L3-P17 | hold | 207.465 | 2500 |
| L3-P18 | runpy | 209.974 | camera_api.py |
| L3-P18 | hold | 210.009 | 1500 |
| L3-P18 | clear | 211.516 | B |
| L3-P18 | type | 212.95 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 215.557 | 2500 |
| L3-P18 | vshow | 218.062 |  |
| L3-P18 | hold | 218.607 | 300 |
| L3-P18 | vclick | 218.921 | 500 450 |
| L3-P18 | hold | 219.496 | 300 |
| L3-P18 | vkey | 219.809 | ctrl+g |
| L3-P18 | hold | 220.53 | 500 |
| L3-P18 | vtext | 221.044 | 2 30 |
| L3-P18 | vkey | 221.764 | enter |
| L3-P18 | hold | 222.481 | 400 |
| L3-P18 | vkey | 222.889 | home |
| L3-P18 | hold | 223.561 | 150 |
| L3-P18 | vkey | 223.73 | shift+end |
| L3-P18 | hold | 224.421 | 150 |
| L3-P18 | vtext | 224.579 | curl -s -f --max-time 5 --retry 3 -o "data/order_$1.json" "http://localhost:8000/orders/$1" 30 |
| L3-P18 | hold | 228.3 | 400 |
| L3-P18 | vkey | 228.713 | ctrl+s |
| L3-P18 | hold | 229.387 | 2500 |
| L3-P18 | vkey | 231.889 | ctrl+s |
| L3-P18 | hold | 232.59 | 2000 |
| L3-P18 | vhide | 234.605 |  |
| L3-P18 | hold | 234.951 | 300 |
| L3-P18 | clear | 235.251 | B |
| L3-P18 | type | 236.722 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 239.296 | 5000 |
| L3-P19 | key | 244.311 | A ctrlc |
| L3-P19 | hold | 245.643 | 1500 |
| L3-P19 | type | 247.152 | B bash scripts/get_all.sh 35 |
| L3-P19 | hold | 249.159 | 1200 |
| L3-P19 | type | 250.361 | B echo $? 35 |
| L3-P19 | hold | 251.674 | 700 |
| L3-P19 | type | 252.385 | B ls data 35 |
| L3-P19 | hold | 253.683 | 3000 |
| L3-P01 | fitbox | 256.692 | B 3000 840 |
| L3-P01 | hold | 257.225 | 300 |
| L3-P01 | fitbox | 257.54 | A 120 1680 |
| L3-P01 | hold | 258.064 | 500 |
| L3-P01 | startapi | 258.567 |  |
| L3-P01 | hold | 260.604 | 1200 |
| L3-P01 | clear | 261.808 | A |
| L3-P01 | type | 263.251 | A bash scripts/get_order.sh 1007 35 |
| L3-P01 | hold | 265.588 | 1400 |
| L3-P01 | type | 266.994 | A bash scripts/get_order.sh 9999 35 |
| L3-P01 | hold | 269.345 | 3000 |
