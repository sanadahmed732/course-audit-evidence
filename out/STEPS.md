| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P02 | clear | 3.84 | A |
| L3-P02 | type | 5.276 | A python scripts/orders_api.py 35 |
| L3-P02 | hold | 7.535 | 1600 |
| L3-P02 | clear | 9.147 | B |
| L3-P02 | type | 10.626 | B mkdir data 35 |
| L3-P02 | hold | 12.052 | 700 |
| L3-P02 | type | 12.762 | B ls 35 |
| L3-P02 | hold | 13.824 | 2600 |
| L3-P03 | clear | 16.436 | B |
| L3-P03 | type | 17.903 | B curl -s http://localhost:8000/orders/9999 > logs/wrong.txt 35 |
| L3-P03 | hold | 21.496 | 900 |
| L3-P03 | type | 22.412 | B echo $? 35 |
| L3-P03 | hold | 23.696 | 700 |
| L3-P03 | type | 24.41 | B cat logs/wrong.txt 35 |
| L3-P03 | hold | 26.226 | 4000 |
| L3-P05 | clear | 30.24 | B |
| L3-P05 | type | 31.699 | B curl -s -o logs/try.txt -w "%{http_code}\n" http://localhost:8000/orders/9999 35 |
| L3-P05 | hold | 36.254 | 1400 |
| L3-P05 | type | 37.66 | B echo $? 35 |
| L3-P05 | hold | 38.981 | 3000 |
| L3-P06 | clear | 41.995 | B |
| L3-P06 | type | 43.433 | B curl -s -f -o data/order_9999.json http://localhost:8000/orders/9999 35 |
| L3-P06 | hold | 47.479 | 900 |
| L3-P06 | type | 48.395 | B echo $? 35 |
| L3-P06 | hold | 49.716 | 700 |
| L3-P06 | type | 50.416 | B ls data 35 |
| L3-P06 | hold | 51.719 | 3000 |
| L3-P07 | mkfile | 54.725 | C:\course\03\scripts\get_order.sh |
| L3-P07 | launchV | 54.727 | C:\course\03 |
| L3-P07 | hold | 58.887 | 2500 |
| L3-P07 | vkey | 61.397 | ctrl+p |
| L3-P07 | hold | 62.224 | 700 |
| L3-P07 | vtext | 62.926 | get_order 30 |
| L3-P07 | hold | 63.883 | 600 |
| L3-P07 | vkey | 64.505 | enter |
| L3-P07 | hold | 65.224 | 1200 |
| L3-P07 | vtext | 66.426 | #!/usr/bin/env bash 30 |
| L3-P07 | vkey | 67.709 | enter |
| L3-P07 | vtext | 68.43 | curl -s -f -o "data/order_$1.json" "http://localhost:8000/orders/$1" 30 |
| L3-P07 | vkey | 71.228 | enter |
| L3-P07 | hold | 71.946 | 300 |
| L3-P07 | vkey | 72.261 | ctrl+s |
| L3-P07 | hold | 72.943 | 900 |
| L3-P07 | vkey | 73.851 | ctrl+shift+p |
| L3-P07 | hold | 74.82 | 600 |
| L3-P07 | vtext | 75.421 | end of line 30 |
| L3-P07 | hold | 76.515 | 600 |
| L3-P07 | vkey | 77.118 | enter |
| L3-P07 | hold | 77.859 | 600 |
| L3-P07 | vtext | 78.462 | lf 30 |
| L3-P07 | hold | 79.198 | 400 |
| L3-P07 | vkey | 79.615 | enter |
| L3-P07 | hold | 80.323 | 400 |
| L3-P07 | vkey | 80.727 | ctrl+s |
| L3-P07 | hold | 81.444 | 1500 |
| L3-P08 | vhide | 82.949 |  |
| L3-P08 | hold | 83.308 | 300 |
| L3-P08 | clear | 83.621 | B |
| L3-P08 | type | 85.077 | B bash scripts/get_order.sh 1003 35 |
| L3-P08 | hold | 87.404 | 900 |
| L3-P08 | type | 88.33 | B echo $? 35 |
| L3-P08 | hold | 89.655 | 500 |
| L3-P08 | type | 90.169 | B bash scripts/get_order.sh 9999 35 |
| L3-P08 | hold | 92.574 | 900 |
| L3-P08 | type | 93.49 | B echo $? 35 |
| L3-P08 | hold | 94.773 | 500 |
| L3-P08 | type | 95.277 | B ls data 35 |
| L3-P08 | hold | 96.581 | 2600 |
| L3-P09 | vshow | 99.185 |  |
| L3-P09 | hold | 99.715 | 300 |
| L3-P09 | vclick | 100.029 | 500 450 |
| L3-P09 | hold | 100.654 | 200 |
| L3-P09 | vkey | 100.867 | ctrl+end |
| L3-P09 | hold | 101.571 | 400 |
| L3-P09 | vtext | 101.974 | code=$? 30 |
| L3-P09 | vkey | 102.931 | enter |
| L3-P09 | vtext | 103.664 | if [ $code -ne 0 ]; then 30 |
| L3-P09 | vkey | 105.119 | enter |
| L3-P09 | vtext | 105.853 |   echo "STOPPED: curl said $code" 30 |
| L3-P09 | vkey | 107.654 | enter |
| L3-P09 | vtext | 108.383 |   exit $code 30 |
| L3-P09 | vkey | 109.523 | enter |
| L3-P09 | vtext | 110.233 | fi 30 |
| L3-P09 | vkey | 110.975 | enter |
| L3-P09 | vtext | 111.717 | echo "Saved order $1" 30 |
| L3-P09 | vkey | 113.132 | enter |
| L3-P09 | hold | 113.867 | 300 |
| L3-P09 | vkey | 114.179 | ctrl+s |
| L3-P09 | hold | 114.858 | 1200 |
| L3-P10 | vhide | 116.073 |  |
| L3-P10 | hold | 116.4 | 300 |
| L3-P10 | clear | 116.7 | B |
| L3-P10 | type | 118.14 | B bash scripts/get_order.sh 1007 35 |
| L3-P10 | hold | 120.527 | 900 |
| L3-P10 | type | 121.444 | B bash scripts/get_order.sh 9999 35 |
| L3-P10 | hold | 123.802 | 900 |
| L3-P10 | type | 124.702 | B echo $? 35 |
| L3-P10 | hold | 126.016 | 2600 |
| L3-P12 | clear | 128.624 | B |
| L3-P12 | type | 130.05 | B curl -s -f -w "%{http_code}\n" http://localhost:8000/old 35 |
| L3-P12 | hold | 133.559 | 1200 |
| L3-P12 | type | 134.774 | B curl -s -f http://localhost:8000/old | python -m json.tool 35 |
| L3-P12 | hold | 138.416 | 1200 |
| L3-P12 | type | 139.625 | B echo $? 35 |
| L3-P12 | hold | 140.848 | 2600 |
| L3-P14 | clear | 143.459 | B |
| L3-P14 | type | 144.881 | B curl -s -f --retry 3 http://localhost:8000/busy 35 |
| L3-P14 | hold | 147.531 | 4500 |
| L3-P14 | focus | 152.034 | A |
| L3-P14 | hold | 152.464 | 3000 |
| L3-P15 | vshow | 155.474 |  |
| L3-P15 | hold | 156.008 | 300 |
| L3-P15 | vclick | 156.309 | 500 450 |
| L3-P15 | hold | 156.874 | 200 |
| L3-P15 | vkey | 157.079 | ctrl+g |
| L3-P15 | hold | 157.808 | 500 |
| L3-P15 | vtext | 158.329 | 2 30 |
| L3-P15 | vkey | 159.028 | enter |
| L3-P15 | hold | 159.76 | 400 |
| L3-P15 | vkey | 160.168 | home |
| L3-P15 | hold | 160.838 | 200 |
| L3-P15 | vkey | 161.039 | shift+right:10 |
| L3-P15 | hold | 162.056 | 200 |
| L3-P15 | vtext | 162.26 | curl -s -f --max-time 5 --retry 3 30 |
| L3-P15 | hold | 164.064 | 200 |
| L3-P15 | vkey | 164.263 | ctrl+s |
| L3-P15 | hold | 164.979 | 700 |
| L3-P15 | vhide | 165.683 |  |
| L3-P15 | hold | 166.042 | 200 |
| L3-P15 | type | 166.245 | B bash scripts/get_order.sh 1007 35 |
| L3-P15 | hold | 168.603 | 2600 |
| L3-P17 | clear | 171.207 | B |
| L3-P17 | type | 172.635 | B cp scripts/get_order.sh scripts/get_all.sh 35 |
| L3-P17 | hold | 175.547 | 600 |
| L3-P17 | vshow | 176.163 |  |
| L3-P17 | hold | 176.683 | 300 |
| L3-P17 | vclick | 176.998 | 500 450 |
| L3-P17 | hold | 177.59 | 200 |
| L3-P17 | vkey | 177.795 | ctrl+p |
| L3-P17 | hold | 178.589 | 600 |
| L3-P17 | vtext | 179.199 | get_all 30 |
| L3-P17 | hold | 180.088 | 500 |
| L3-P17 | vkey | 180.595 | enter |
| L3-P17 | hold | 181.305 | 1000 |
| L3-P17 | vkey | 182.305 | ctrl+g |
| L3-P17 | hold | 182.994 | 400 |
| L3-P17 | vtext | 183.399 | 2 30 |
| L3-P17 | vkey | 184.089 | enter |
| L3-P17 | hold | 184.825 | 300 |
| L3-P17 | vkey | 185.15 | home |
| L3-P17 | hold | 185.809 | 200 |
| L3-P17 | vkey | 186.022 | right:44 |
| L3-P17 | hold | 188.198 | 150 |
| L3-P17 | vkey | 188.355 | shift+right:13 |
| L3-P17 | hold | 189.541 | 150 |
| L3-P17 | vtext | 189.691 | orders.json 30 |
| L3-P17 | hold | 190.702 | 250 |
| L3-P17 | vkey | 190.952 | end |
| L3-P17 | hold | 191.603 | 150 |
| L3-P17 | vkey | 191.761 | left |
| L3-P17 | hold | 192.385 | 100 |
| L3-P17 | vkey | 192.494 | shift+left:9 |
| L3-P17 | hold | 193.51 | 150 |
| L3-P17 | vtext | 193.667 | orders 30 |
| L3-P17 | hold | 194.541 | 250 |
| L3-P17 | vkey | 194.804 | ctrl+g |
| L3-P17 | hold | 195.479 | 400 |
| L3-P17 | vtext | 195.885 | 8 30 |
| L3-P17 | vkey | 196.589 | enter |
| L3-P17 | hold | 197.34 | 300 |
| L3-P17 | vkey | 197.665 | home |
| L3-P17 | hold | 198.306 | 200 |
| L3-P17 | vkey | 198.509 | right:12 |
| L3-P17 | hold | 199.541 | 150 |
| L3-P17 | vkey | 199.699 | shift+right:8 |
| L3-P17 | hold | 200.651 | 150 |
| L3-P17 | vtext | 200.808 | all orders 30 |
| L3-P17 | hold | 201.806 | 250 |
| L3-P17 | vkey | 202.07 | ctrl+s |
| L3-P17 | hold | 202.744 | 800 |
| L3-P17 | vkey | 203.554 | ctrl+w |
| L3-P17 | hold | 204.33 | 500 |
| L3-P17 | vhide | 204.841 |  |
| L3-P17 | hold | 205.183 | 200 |
| L3-P17 | type | 205.389 | B bash scripts/get_all.sh 35 |
| L3-P17 | hold | 207.405 | 1000 |
| L3-P17 | type | 208.41 | B python -m json.tool data/orders.json | grep order_id | wc -l 35 |
| L3-P17 | hold | 212.127 | 2500 |
| L3-P18 | runpy | 214.647 | camera_api.py |
| L3-P18 | clear | 214.677 | B |
| L3-P18 | type | 216.101 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 218.768 | 4500 |
| L3-P18 | vshow | 223.274 |  |
| L3-P18 | hold | 223.807 | 300 |
| L3-P18 | vclick | 224.107 | 500 450 |
| L3-P18 | hold | 224.68 | 200 |
| L3-P18 | vkey | 224.886 | ctrl+g |
| L3-P18 | hold | 225.621 | 500 |
| L3-P18 | vtext | 226.129 | 2 30 |
| L3-P18 | vkey | 226.84 | enter |
| L3-P18 | hold | 227.558 | 400 |
| L3-P18 | vkey | 227.965 | home |
| L3-P18 | hold | 228.622 | 200 |
| L3-P18 | vkey | 228.821 | shift+right:7 |
| L3-P18 | hold | 229.714 | 200 |
| L3-P18 | vtext | 229.918 | curl -s -f 30 |
| L3-P18 | hold | 230.994 | 200 |
| L3-P18 | vkey | 231.194 | ctrl+s |
| L3-P18 | hold | 231.907 | 800 |
| L3-P18 | vhide | 232.727 |  |
| L3-P18 | hold | 233.058 | 200 |
| L3-P18 | clear | 233.263 | B |
| L3-P18 | type | 234.702 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 237.304 | 4500 |
| L3-P19 | key | 241.819 | A ctrlc |
| L3-P19 | hold | 243.16 | 1500 |
| L3-P19 | type | 244.661 | B bash scripts/get_all.sh 35 |
| L3-P19 | hold | 246.703 | 1200 |
| L3-P19 | type | 247.904 | B echo $? 35 |
| L3-P19 | hold | 249.216 | 700 |
| L3-P19 | type | 249.926 | B ls data 35 |
| L3-P19 | hold | 251.206 | 3000 |
| L3-P01 | fitbox | 254.21 | B 3000 840 |
| L3-P01 | hold | 254.73 | 300 |
| L3-P01 | fitbox | 255.03 | A 120 1680 |
| L3-P01 | hold | 255.569 | 500 |
| L3-P01 | startapi | 256.074 |  |
| L3-P01 | hold | 258.1 | 1200 |
| L3-P01 | clear | 259.299 | A |
| L3-P01 | type | 260.77 | A bash scripts/get_order.sh 1007 35 |
| L3-P01 | hold | 263.141 | 1400 |
| L3-P01 | type | 264.548 | A bash scripts/get_order.sh 9999 35 |
| L3-P01 | hold | 266.906 | 3000 |
