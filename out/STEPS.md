| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P02 | clear | 3.838 | A |
| L3-P02 | type | 5.318 | A python scripts/orders_api.py 35 |
| L3-P02 | hold | 7.576 | 1600 |
| L3-P02 | clear | 9.185 | B |
| L3-P02 | type | 10.641 | B mkdir data 35 |
| L3-P02 | hold | 12.072 | 700 |
| L3-P02 | type | 12.776 | B ls 35 |
| L3-P02 | hold | 13.852 | 2600 |
| L3-P03 | clear | 16.471 | B |
| L3-P03 | type | 17.916 | B curl -s http://localhost:8000/orders/9999 > logs/wrong.txt 35 |
| L3-P03 | hold | 21.564 | 900 |
| L3-P03 | type | 22.467 | B echo $? 35 |
| L3-P03 | hold | 23.762 | 700 |
| L3-P03 | type | 24.472 | B cat logs/wrong.txt 35 |
| L3-P03 | hold | 26.303 | 4000 |
| L3-P05 | clear | 30.324 | B |
| L3-P05 | type | 31.781 | B curl -s -o logs/try.txt -w "%{http_code}\n" http://localhost:8000/orders/9999 35 |
| L3-P05 | hold | 36.216 | 1400 |
| L3-P05 | type | 37.619 | B echo $? 35 |
| L3-P05 | hold | 38.914 | 3000 |
| L3-P06 | clear | 41.921 | B |
| L3-P06 | type | 43.356 | B curl -s -f -o data/order_9999.json http://localhost:8000/orders/9999 35 |
| L3-P06 | hold | 47.429 | 900 |
| L3-P06 | type | 48.344 | B echo $? 35 |
| L3-P06 | hold | 49.626 | 700 |
| L3-P06 | type | 50.334 | B ls data 35 |
| L3-P06 | hold | 51.631 | 3000 |
| L3-P07 | mkfile | 54.65 | C:\course\03\scripts\get_order.sh |
| L3-P07 | launchV | 54.653 | C:\course\03 |
| L3-P07 | hold | 59.054 | 2500 |
| L3-P07 | vkey | 61.555 | ctrl+p |
| L3-P07 | hold | 62.339 | 700 |
| L3-P07 | vtext | 63.039 | get_order 30 |
| L3-P07 | hold | 63.996 | 600 |
| L3-P07 | vkey | 64.612 | enter |
| L3-P07 | hold | 65.353 | 1200 |
| L3-P07 | vtext | 66.566 | #!/usr/bin/env bash 30 |
| L3-P07 | vkey | 67.864 | enter |
| L3-P07 | vtext | 68.582 | curl -s -f -o "data/order_$1.json" "http://localhost:8000/orders/$1" 30 |
| L3-P07 | vkey | 71.401 | enter |
| L3-P07 | hold | 72.117 | 300 |
| L3-P07 | vkey | 72.428 | ctrl+s |
| L3-P07 | hold | 73.129 | 900 |
| L3-P07 | vkey | 74.039 | ctrl+shift+p |
| L3-P07 | hold | 75.021 | 600 |
| L3-P07 | vtext | 75.622 | end of line 30 |
| L3-P07 | hold | 76.713 | 600 |
| L3-P07 | vkey | 77.326 | enter |
| L3-P07 | hold | 78.039 | 600 |
| L3-P07 | vtext | 78.647 | lf 30 |
| L3-P07 | hold | 79.383 | 400 |
| L3-P07 | vkey | 79.802 | enter |
| L3-P07 | hold | 80.507 | 400 |
| L3-P07 | vkey | 80.926 | ctrl+s |
| L3-P07 | hold | 81.603 | 1500 |
| L3-P08 | vhide | 83.112 |  |
| L3-P08 | hold | 83.46 | 300 |
| L3-P08 | clear | 83.773 | B |
| L3-P08 | type | 85.228 | B bash scripts/get_order.sh 1003 35 |
| L3-P08 | hold | 87.556 | 900 |
| L3-P08 | type | 88.471 | B echo $? 35 |
| L3-P08 | hold | 89.779 | 500 |
| L3-P08 | type | 90.282 | B bash scripts/get_order.sh 9999 35 |
| L3-P08 | hold | 92.633 | 900 |
| L3-P08 | type | 93.549 | B echo $? 35 |
| L3-P08 | hold | 94.843 | 500 |
| L3-P08 | type | 95.346 | B ls data 35 |
| L3-P08 | hold | 96.627 | 2600 |
| L3-P09 | vshow | 99.246 |  |
| L3-P09 | hold | 99.789 | 300 |
| L3-P09 | vclick | 100.102 | 500 450 |
| L3-P09 | hold | 100.673 | 200 |
| L3-P09 | vkey | 100.878 | ctrl+end |
| L3-P09 | hold | 101.599 | 400 |
| L3-P09 | vtext | 102.018 | code=$? 30 |
| L3-P09 | vkey | 102.988 | enter |
| L3-P09 | vtext | 103.694 | if [ $code -ne 0 ]; then 30 |
| L3-P09 | vkey | 105.226 | enter |
| L3-P09 | vtext | 105.961 |   echo "STOPPED: curl said $code" 30 |
| L3-P09 | vkey | 107.723 | enter |
| L3-P09 | vtext | 108.443 |   exit $code 30 |
| L3-P09 | vkey | 109.598 | enter |
| L3-P09 | vtext | 110.315 | fi 30 |
| L3-P09 | vkey | 111.049 | enter |
| L3-P09 | vtext | 111.771 | echo "Saved order $1" 30 |
| L3-P09 | vkey | 113.131 | enter |
| L3-P09 | hold | 113.881 | 300 |
| L3-P09 | vkey | 114.192 | ctrl+s |
| L3-P09 | hold | 114.88 | 1200 |
| L3-P10 | vhide | 116.087 |  |
| L3-P10 | hold | 116.415 | 300 |
| L3-P10 | clear | 116.73 | B |
| L3-P10 | type | 118.185 | B bash scripts/get_order.sh 1007 35 |
| L3-P10 | hold | 120.559 | 900 |
| L3-P10 | type | 121.466 | B bash scripts/get_order.sh 9999 35 |
| L3-P10 | hold | 123.832 | 900 |
| L3-P10 | type | 124.748 | B echo $? 35 |
| L3-P10 | hold | 126.058 | 2600 |
| L3-P12 | clear | 128.678 | B |
| L3-P12 | type | 130.128 | B curl -s -f -w "%{http_code}\n" http://localhost:8000/old 35 |
| L3-P12 | hold | 133.646 | 1200 |
| L3-P12 | type | 134.847 | B curl -s -f http://localhost:8000/old | python -m json.tool 35 |
| L3-P12 | hold | 138.436 | 1200 |
| L3-P12 | type | 139.635 | B echo $? 35 |
| L3-P12 | hold | 140.904 | 2600 |
| L3-P14 | clear | 143.519 | B |
| L3-P14 | type | 144.954 | B curl -s -f --retry 3 http://localhost:8000/busy 35 |
| L3-P14 | hold | 148.089 | 4500 |
| L3-P14 | focus | 152.592 | A |
| L3-P14 | hold | 153.019 | 3000 |
| L3-P15 | vshow | 156.035 |  |
| L3-P15 | hold | 156.582 | 300 |
| L3-P15 | vclick | 156.883 | 500 450 |
| L3-P15 | hold | 157.464 | 200 |
| L3-P15 | vkey | 157.667 | ctrl+g |
| L3-P15 | hold | 158.382 | 500 |
| L3-P15 | vtext | 158.882 | 2 30 |
| L3-P15 | vkey | 159.6 | enter |
| L3-P15 | hold | 160.337 | 400 |
| L3-P15 | vkey | 160.753 | home |
| L3-P15 | hold | 161.411 | 200 |
| L3-P15 | vkey | 161.616 | shift+right:10 |
| L3-P15 | hold | 162.661 | 200 |
| L3-P15 | vtext | 162.867 | curl -s -f --max-time 5 --retry 3 30 |
| L3-P15 | hold | 164.677 | 200 |
| L3-P15 | vkey | 164.892 | ctrl+s |
| L3-P15 | hold | 165.586 | 700 |
| L3-P15 | vhide | 166.286 |  |
| L3-P15 | hold | 166.647 | 200 |
| L3-P15 | type | 166.851 | B bash scripts/get_order.sh 1007 35 |
| L3-P15 | hold | 169.221 | 2600 |
| L3-P17 | clear | 171.828 | B |
| L3-P17 | type | 173.265 | B cp scripts/get_order.sh scripts/get_all.sh 35 |
| L3-P17 | hold | 176.125 | 700 |
| L3-P17 | vshow | 176.835 |  |
| L3-P17 | hold | 177.367 | 300 |
| L3-P17 | vclick | 177.679 | 500 450 |
| L3-P17 | hold | 178.26 | 200 |
| L3-P17 | vkey | 178.464 | ctrl+p |
| L3-P17 | hold | 179.254 | 600 |
| L3-P17 | vtext | 179.856 | get_all 30 |
| L3-P17 | hold | 180.739 | 500 |
| L3-P17 | vkey | 181.24 | enter |
| L3-P17 | hold | 182.037 | 1000 |
| L3-P17 | vkey | 183.048 | ctrl+h |
| L3-P17 | hold | 183.88 | 400 |
| L3-P17 | vtext | 184.284 | order_$1.json 30 |
| L3-P17 | hold | 185.631 | 300 |
| L3-P17 | vkey | 185.943 | tab |
| L3-P17 | hold | 186.6 | 200 |
| L3-P17 | vtext | 186.815 | orders.json 30 |
| L3-P17 | hold | 187.85 | 300 |
| L3-P17 | vkey | 188.174 | ctrl+alt+enter |
| L3-P17 | hold | 189.038 | 300 |
| L3-P17 | vkey | 189.362 | esc |
| L3-P17 | hold | 190.068 | 300 |
| L3-P17 | vkey | 190.395 | ctrl+h |
| L3-P17 | hold | 191.211 | 400 |
| L3-P17 | vtext | 191.614 | orders/$1 30 |
| L3-P17 | hold | 192.583 | 300 |
| L3-P17 | vkey | 192.893 | tab |
| L3-P17 | hold | 193.537 | 200 |
| L3-P17 | vtext | 193.741 | orders 30 |
| L3-P17 | hold | 194.628 | 300 |
| L3-P17 | vkey | 194.927 | ctrl+alt+enter |
| L3-P17 | hold | 195.816 | 300 |
| L3-P17 | vkey | 196.119 | esc |
| L3-P17 | hold | 196.851 | 300 |
| L3-P17 | vkey | 197.162 | ctrl+h |
| L3-P17 | hold | 197.992 | 400 |
| L3-P17 | vtext | 198.417 | order $1 30 |
| L3-P17 | hold | 199.336 | 300 |
| L3-P17 | vkey | 199.659 | tab |
| L3-P17 | hold | 200.303 | 200 |
| L3-P17 | vtext | 200.508 | all orders 30 |
| L3-P17 | hold | 201.525 | 300 |
| L3-P17 | vkey | 201.84 | ctrl+alt+enter |
| L3-P17 | hold | 202.711 | 300 |
| L3-P17 | vkey | 203.027 | esc |
| L3-P17 | hold | 203.757 | 300 |
| L3-P17 | vkey | 204.069 | ctrl+s |
| L3-P17 | hold | 204.772 | 900 |
| L3-P17 | vhide | 205.679 |  |
| L3-P17 | hold | 206.009 | 200 |
| L3-P17 | type | 206.211 | B bash scripts/get_all.sh 35 |
| L3-P17 | hold | 208.273 | 1200 |
| L3-P17 | type | 209.476 | B python -m json.tool data/orders.json | grep order_id | wc -l 35 |
| L3-P17 | hold | 213.227 | 2800 |
| L3-P18 | runpy | 216.043 | scripts/camera_api.py |
| L3-P18 | clear | 216.11 | B |
| L3-P18 | type | 217.536 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 220.16 | 4500 |
| L3-P18 | vshow | 224.677 |  |
| L3-P18 | hold | 225.205 | 300 |
| L3-P18 | vclick | 225.505 | 500 450 |
| L3-P18 | hold | 226.07 | 200 |
| L3-P18 | vkey | 226.274 | ctrl+p |
| L3-P18 | hold | 227.069 | 600 |
| L3-P18 | vtext | 227.685 | get_order 30 |
| L3-P18 | hold | 228.707 | 500 |
| L3-P18 | vkey | 229.208 | enter |
| L3-P18 | hold | 229.942 | 1000 |
| L3-P18 | vkey | 230.955 | ctrl+g |
| L3-P18 | hold | 231.66 | 500 |
| L3-P18 | vtext | 232.16 | 2 30 |
| L3-P18 | vkey | 232.879 | enter |
| L3-P18 | hold | 233.598 | 400 |
| L3-P18 | vkey | 234.004 | home |
| L3-P18 | hold | 234.662 | 200 |
| L3-P18 | vkey | 234.877 | shift+right:7 |
| L3-P18 | hold | 235.827 | 200 |
| L3-P18 | vtext | 236.036 | curl -s -f 30 |
| L3-P18 | hold | 237.023 | 200 |
| L3-P18 | vkey | 237.25 | ctrl+s |
| L3-P18 | hold | 237.926 | 800 |
| L3-P18 | vhide | 238.725 |  |
| L3-P18 | hold | 239.067 | 200 |
| L3-P18 | clear | 239.287 | B |
| L3-P18 | type | 240.754 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 243.324 | 4500 |
| L3-P19 | key | 247.832 | A ctrlc |
| L3-P19 | hold | 249.182 | 1500 |
| L3-P19 | type | 250.695 | B bash scripts/get_all.sh 35 |
| L3-P19 | hold | 252.746 | 1200 |
| L3-P19 | type | 253.946 | B echo $? 35 |
| L3-P19 | hold | 255.245 | 700 |
| L3-P19 | type | 255.956 | B ls data 35 |
| L3-P19 | hold | 257.237 | 3000 |
| L3-P01 | fitbox | 260.241 | B 3000 840 |
| L3-P01 | hold | 260.759 | 300 |
| L3-P01 | fitbox | 261.075 | A 120 1680 |
| L3-P01 | hold | 261.613 | 500 |
| L3-P01 | startapi | 262.116 |  |
| L3-P01 | hold | 264.157 | 1200 |
| L3-P01 | clear | 265.359 | A |
| L3-P01 | type | 266.825 | A bash scripts/get_order.sh 1007 35 |
| L3-P01 | hold | 269.2 | 1400 |
| L3-P01 | type | 270.6 | A bash scripts/get_order.sh 9999 35 |
| L3-P01 | hold | 272.943 | 3000 |
