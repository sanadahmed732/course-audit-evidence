| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P02 | clear | 3.838 | A |
| L3-P02 | type | 5.276 | A python scripts/orders_api.py 35 |
| L3-P02 | hold | 7.482 | 1600 |
| L3-P02 | clear | 9.09 | B |
| L3-P02 | type | 10.518 | B mkdir data 35 |
| L3-P02 | hold | 11.959 | 700 |
| L3-P02 | type | 12.68 | B ls 35 |
| L3-P02 | hold | 13.746 | 2600 |
| L3-P03 | clear | 16.366 | B |
| L3-P03 | type | 17.807 | B curl -s http://localhost:8000/orders/9999 > logs/wrong.txt 35 |
| L3-P03 | hold | 21.408 | 900 |
| L3-P03 | type | 22.311 | B echo $? 35 |
| L3-P03 | hold | 23.616 | 700 |
| L3-P03 | type | 24.329 | B cat logs/wrong.txt 35 |
| L3-P03 | hold | 26.139 | 4000 |
| L3-P05 | clear | 30.16 | B |
| L3-P05 | type | 31.589 | B curl -s -o logs/try.txt -w "%{http_code}\n" http://localhost:8000/orders/9999 35 |
| L3-P05 | hold | 36.045 | 1400 |
| L3-P05 | type | 37.45 | B echo $? 35 |
| L3-P05 | hold | 38.705 | 3000 |
| L3-P06 | clear | 41.709 | B |
| L3-P06 | type | 43.133 | B curl -s -f -o data/order_9999.json http://localhost:8000/orders/9999 35 |
| L3-P06 | hold | 47.134 | 900 |
| L3-P06 | type | 48.04 | B echo $? 35 |
| L3-P06 | hold | 49.328 | 700 |
| L3-P06 | type | 50.03 | B ls data 35 |
| L3-P06 | hold | 51.314 | 3000 |
| L3-P07 | mkfile | 54.326 | C:\course\03\scripts\get_order.sh |
| L3-P07 | launchV | 54.328 | C:\course\03 |
| L3-P07 | hold | 58.442 | 2500 |
| L3-P07 | vkey | 60.95 | ctrl+p |
| L3-P07 | hold | 61.744 | 700 |
| L3-P07 | vtext | 62.456 | get_order 30 |
| L3-P07 | hold | 63.426 | 600 |
| L3-P07 | vkey | 64.037 | enter |
| L3-P07 | hold | 64.754 | 1200 |
| L3-P07 | vtext | 65.956 | #!/usr/bin/env bash 30 |
| L3-P07 | vkey | 67.222 | enter |
| L3-P07 | vtext | 67.942 | curl -s -f -o "data/order_$1.json" "http://localhost:8000/orders/$1" 30 |
| L3-P07 | vkey | 70.783 | enter |
| L3-P07 | hold | 71.489 | 300 |
| L3-P07 | vkey | 71.788 | ctrl+s |
| L3-P07 | hold | 72.488 | 900 |
| L3-P07 | vkey | 73.394 | ctrl+shift+p |
| L3-P07 | hold | 74.36 | 600 |
| L3-P07 | vtext | 74.961 | end of line 30 |
| L3-P07 | hold | 76.023 | 600 |
| L3-P07 | vkey | 76.633 | enter |
| L3-P07 | hold | 77.363 | 600 |
| L3-P07 | vtext | 77.963 | lf 30 |
| L3-P07 | hold | 78.709 | 400 |
| L3-P07 | vkey | 79.111 | enter |
| L3-P07 | hold | 79.833 | 400 |
| L3-P07 | vkey | 80.237 | ctrl+s |
| L3-P07 | hold | 80.912 | 1500 |
| L3-P08 | vhide | 82.429 |  |
| L3-P08 | hold | 82.758 | 300 |
| L3-P08 | clear | 83.072 | B |
| L3-P08 | type | 84.527 | B bash scripts/get_order.sh 1003 35 |
| L3-P08 | hold | 86.883 | 900 |
| L3-P08 | type | 87.792 | B echo $? 35 |
| L3-P08 | hold | 89.074 | 500 |
| L3-P08 | type | 89.579 | B bash scripts/get_order.sh 9999 35 |
| L3-P08 | hold | 91.915 | 900 |
| L3-P08 | type | 92.825 | B echo $? 35 |
| L3-P08 | hold | 94.122 | 500 |
| L3-P08 | type | 94.625 | B ls data 35 |
| L3-P08 | hold | 95.896 | 2600 |
| L3-P09 | vshow | 98.508 |  |
| L3-P09 | hold | 99.072 | 300 |
| L3-P09 | vclick | 99.396 | 500 450 |
| L3-P09 | hold | 99.992 | 200 |
| L3-P09 | vkey | 100.198 | ctrl+end |
| L3-P09 | hold | 100.91 | 400 |
| L3-P09 | vtext | 101.31 | code=$? 30 |
| L3-P09 | vkey | 102.243 | enter |
| L3-P09 | vtext | 102.975 | if [ $code -ne 0 ]; then 30 |
| L3-P09 | vkey | 104.438 | enter |
| L3-P09 | vtext | 105.16 |   echo "STOPPED: curl said $code" 30 |
| L3-P09 | vkey | 106.88 | enter |
| L3-P09 | vtext | 107.598 |   exit $code 30 |
| L3-P09 | vkey | 108.66 | enter |
| L3-P09 | vtext | 109.379 | fi 30 |
| L3-P09 | vkey | 110.145 | enter |
| L3-P09 | vtext | 110.879 | echo "Saved order $1" 30 |
| L3-P09 | vkey | 112.225 | enter |
| L3-P09 | hold | 112.957 | 300 |
| L3-P09 | vkey | 113.257 | ctrl+s |
| L3-P09 | hold | 113.945 | 1200 |
| L3-P10 | vhide | 115.149 |  |
| L3-P10 | hold | 115.471 | 300 |
| L3-P10 | clear | 115.781 | B |
| L3-P10 | type | 117.239 | B bash scripts/get_order.sh 1007 35 |
| L3-P10 | hold | 119.56 | 900 |
| L3-P10 | type | 120.468 | B bash scripts/get_order.sh 9999 35 |
| L3-P10 | hold | 122.805 | 900 |
| L3-P10 | type | 123.711 | B echo $? 35 |
| L3-P10 | hold | 125.011 | 2600 |
| L3-P12 | clear | 127.626 | B |
| L3-P12 | type | 129.049 | B curl -s -f -w "%{http_code}\n" http://localhost:8000/old 35 |
| L3-P12 | hold | 132.513 | 1200 |
| L3-P12 | type | 133.714 | B curl -s -f http://localhost:8000/old | python -m json.tool 35 |
| L3-P12 | hold | 137.27 | 1200 |
| L3-P12 | type | 138.473 | B echo $? 35 |
| L3-P12 | hold | 139.762 | 2600 |
| L3-P14 | clear | 142.377 | B |
| L3-P14 | type | 143.797 | B curl -s -f --retry 3 http://localhost:8000/busy 35 |
| L3-P14 | hold | 146.924 | 4500 |
| L3-P14 | focus | 151.436 | A |
| L3-P14 | hold | 151.845 | 3000 |
| L3-P15 | vshow | 154.848 |  |
| L3-P15 | hold | 155.396 | 300 |
| L3-P15 | vclick | 155.696 | 500 450 |
| L3-P15 | hold | 156.285 | 200 |
| L3-P15 | vkey | 156.486 | ctrl+g |
| L3-P15 | hold | 157.193 | 500 |
| L3-P15 | vtext | 157.707 | 2 30 |
| L3-P15 | vkey | 158.402 | enter |
| L3-P15 | hold | 159.136 | 400 |
| L3-P15 | vkey | 159.551 | home |
| L3-P15 | hold | 160.207 | 200 |
| L3-P15 | vkey | 160.406 | shift+right:10 |
| L3-P15 | hold | 161.443 | 200 |
| L3-P15 | vtext | 161.644 | curl -s -f --max-time 5 --retry 3 30 |
| L3-P15 | hold | 163.426 | 200 |
| L3-P15 | vkey | 163.625 | ctrl+s |
| L3-P15 | hold | 164.317 | 700 |
| L3-P15 | vhide | 165.016 |  |
| L3-P15 | hold | 165.348 | 200 |
| L3-P15 | type | 165.551 | B bash scripts/get_order.sh 1007 35 |
| L3-P15 | hold | 167.9 | 2600 |
| L3-P17 | clear | 170.517 | B |
| L3-P17 | type | 171.938 | B cp scripts/get_order.sh scripts/get_all.sh 35 |
| L3-P17 | hold | 174.854 | 700 |
| L3-P17 | vshow | 175.562 |  |
| L3-P17 | hold | 176.128 | 300 |
| L3-P17 | vclick | 176.432 | 500 450 |
| L3-P17 | hold | 177.022 | 200 |
| L3-P17 | vkey | 177.222 | ctrl+p |
| L3-P17 | hold | 178.02 | 600 |
| L3-P17 | vtext | 178.629 | get_all 30 |
| L3-P17 | hold | 179.511 | 500 |
| L3-P17 | vkey | 180.02 | enter |
| L3-P17 | hold | 180.739 | 1000 |
| L3-P17 | vkey | 181.739 | ctrl+h |
| L3-P17 | hold | 182.569 | 400 |
| L3-P17 | vkey | 182.971 | ctrl+a |
| L3-P17 | vtext | 183.663 | order_$1.json 30 |
| L3-P17 | hold | 184.754 | 300 |
| L3-P17 | vkey | 185.067 | tab |
| L3-P17 | hold | 185.724 | 200 |
| L3-P17 | vkey | 185.923 | ctrl+a |
| L3-P17 | vtext | 186.63 | orders.json 30 |
| L3-P17 | hold | 187.629 | 300 |
| L3-P17 | vkey | 187.93 | ctrl+alt+enter |
| L3-P17 | hold | 188.803 | 300 |
| L3-P17 | vkey | 189.104 | esc |
| L3-P17 | hold | 189.848 | 300 |
| L3-P17 | vkey | 190.161 | ctrl+h |
| L3-P17 | hold | 190.974 | 400 |
| L3-P17 | vkey | 191.379 | ctrl+a |
| L3-P17 | vtext | 192.082 | orders/$1 30 |
| L3-P17 | hold | 193.025 | 300 |
| L3-P17 | vkey | 193.35 | tab |
| L3-P17 | hold | 193.992 | 200 |
| L3-P17 | vkey | 194.192 | ctrl+a |
| L3-P17 | vtext | 194.88 | orders 30 |
| L3-P17 | hold | 195.724 | 300 |
| L3-P17 | vkey | 196.035 | ctrl+alt+enter |
| L3-P17 | hold | 196.896 | 300 |
| L3-P17 | vkey | 197.207 | esc |
| L3-P17 | hold | 197.927 | 300 |
| L3-P17 | vkey | 198.239 | ctrl+h |
| L3-P17 | hold | 199.053 | 400 |
| L3-P17 | vkey | 199.457 | ctrl+a |
| L3-P17 | vtext | 200.161 | order $1 30 |
| L3-P17 | hold | 201.074 | 300 |
| L3-P17 | vkey | 201.393 | tab |
| L3-P17 | hold | 202.038 | 200 |
| L3-P17 | vkey | 202.239 | ctrl+a |
| L3-P17 | vtext | 202.947 | all orders 30 |
| L3-P17 | hold | 203.945 | 300 |
| L3-P17 | vkey | 204.245 | ctrl+alt+enter |
| L3-P17 | hold | 205.119 | 300 |
| L3-P17 | vkey | 205.442 | esc |
| L3-P17 | hold | 206.147 | 300 |
| L3-P17 | vkey | 206.457 | ctrl+s |
| L3-P17 | hold | 207.147 | 900 |
| L3-P17 | vhide | 208.051 |  |
| L3-P17 | hold | 208.371 | 200 |
| L3-P17 | type | 208.581 | B bash scripts/get_all.sh 35 |
| L3-P17 | hold | 210.608 | 1200 |
| L3-P17 | type | 211.807 | B python -m json.tool data/orders.json | grep order_id | wc -l 35 |
| L3-P17 | hold | 215.508 | 2800 |
| L3-P18 | runpy | 218.311 | camera_api.py |
| L3-P18 | clear | 218.334 | B |
| L3-P18 | type | 219.756 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 222.297 | 4500 |
| L3-P18 | vshow | 226.802 |  |
| L3-P18 | hold | 227.337 | 300 |
| L3-P18 | vclick | 227.664 | 500 450 |
| L3-P18 | hold | 228.26 | 200 |
| L3-P18 | vkey | 228.463 | ctrl+p |
| L3-P18 | hold | 229.258 | 600 |
| L3-P18 | vtext | 229.868 | get_order 30 |
| L3-P18 | hold | 230.817 | 500 |
| L3-P18 | vkey | 231.317 | enter |
| L3-P18 | hold | 232.037 | 1000 |
| L3-P18 | vkey | 233.052 | ctrl+g |
| L3-P18 | hold | 233.741 | 500 |
| L3-P18 | vtext | 234.24 | 2 30 |
| L3-P18 | vkey | 234.949 | enter |
| L3-P18 | hold | 235.678 | 400 |
| L3-P18 | vkey | 236.082 | home |
| L3-P18 | hold | 236.754 | 200 |
| L3-P18 | vkey | 236.955 | shift+right:7 |
| L3-P18 | hold | 237.854 | 200 |
| L3-P18 | vtext | 238.057 | curl -s -f 30 |
| L3-P18 | hold | 239.093 | 200 |
| L3-P18 | vkey | 239.302 | ctrl+s |
| L3-P18 | hold | 239.996 | 800 |
| L3-P18 | vhide | 240.816 |  |
| L3-P18 | hold | 241.148 | 200 |
| L3-P18 | clear | 241.351 | B |
| L3-P18 | type | 242.776 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 245.08 | 4500 |
| L3-P19 | key | 249.584 | A ctrlc |
| L3-P19 | hold | 250.905 | 1500 |
| L3-P19 | type | 252.419 | B bash scripts/get_all.sh 35 |
| L3-P19 | hold | 254.423 | 1200 |
| L3-P19 | type | 255.626 | B echo $? 35 |
| L3-P19 | hold | 256.922 | 700 |
| L3-P19 | type | 257.63 | B ls data 35 |
| L3-P19 | hold | 258.921 | 3000 |
| L3-P01 | fitbox | 261.927 | B 3000 840 |
| L3-P01 | hold | 262.447 | 300 |
| L3-P01 | fitbox | 262.762 | A 120 1680 |
| L3-P01 | hold | 263.285 | 500 |
| L3-P01 | startapi | 263.787 |  |
| L3-P01 | hold | 265.817 | 1200 |
| L3-P01 | clear | 267.03 | A |
| L3-P01 | type | 268.493 | A bash scripts/get_order.sh 1007 35 |
| L3-P01 | hold | 270.832 | 1400 |
| L3-P01 | type | 272.232 | A bash scripts/get_order.sh 9999 35 |
| L3-P01 | hold | 274.618 | 3000 |
