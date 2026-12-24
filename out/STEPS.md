| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P02 | clear | 3.86 | A |
| L3-P02 | type | 5.297 | A python scripts/orders_api.py 35 |
| L3-P02 | hold | 7.585 | 1600 |
| L3-P02 | clear | 9.197 | B |
| L3-P02 | type | 10.636 | B mkdir data 35 |
| L3-P02 | hold | 12.076 | 700 |
| L3-P02 | type | 12.787 | B ls 35 |
| L3-P02 | hold | 13.847 | 2600 |
| L3-P03 | clear | 16.461 | B |
| L3-P03 | type | 17.88 | B curl -s http://localhost:8000/orders/9999 > logs/wrong.txt 35 |
| L3-P03 | hold | 21.486 | 900 |
| L3-P03 | type | 22.386 | B echo $? 35 |
| L3-P03 | hold | 23.672 | 700 |
| L3-P03 | type | 24.381 | B cat logs/wrong.txt 35 |
| L3-P03 | hold | 26.193 | 4000 |
| L3-P05 | clear | 30.212 | B |
| L3-P05 | type | 31.656 | B curl -s -o logs/try.txt -w "%{http_code}\n" http://localhost:8000/orders/9999 35 |
| L3-P05 | hold | 36.145 | 1400 |
| L3-P05 | type | 37.551 | B echo $? 35 |
| L3-P05 | hold | 38.859 | 3000 |
| L3-P06 | clear | 41.872 | B |
| L3-P06 | type | 43.294 | B curl -s -f -o data/order_9999.json http://localhost:8000/orders/9999 35 |
| L3-P06 | hold | 47.398 | 900 |
| L3-P06 | type | 48.298 | B echo $? 35 |
| L3-P06 | hold | 49.589 | 700 |
| L3-P06 | type | 50.298 | B ls data 35 |
| L3-P06 | hold | 51.603 | 3000 |
| L3-P07 | mkfile | 54.604 | C:\course\03\scripts\get_order.sh |
| L3-P07 | launchV | 54.607 | C:\course\03 |
| L3-P07 | hold | 58.233 | 2500 |
| L3-P07 | vkey | 60.748 | ctrl+p |
| L3-P07 | hold | 61.54 | 700 |
| L3-P07 | vtext | 62.24 | get_order 30 |
| L3-P07 | hold | 63.197 | 600 |
| L3-P07 | vkey | 63.804 | enter |
| L3-P07 | hold | 64.555 | 1200 |
| L3-P07 | vtext | 65.758 | #!/usr/bin/env bash 30 |
| L3-P07 | vkey | 67.039 | enter |
| L3-P07 | vtext | 67.759 | curl -s -f -o "data/order_$1.json" "http://localhost:8000/orders/$1" 30 |
| L3-P07 | vkey | 70.595 | enter |
| L3-P07 | hold | 71.309 | 300 |
| L3-P07 | vkey | 71.621 | ctrl+s |
| L3-P07 | hold | 72.32 | 900 |
| L3-P07 | vkey | 73.228 | ctrl+shift+p |
| L3-P07 | hold | 74.2 | 600 |
| L3-P07 | vtext | 74.808 | end of line 30 |
| L3-P07 | hold | 75.87 | 600 |
| L3-P07 | vkey | 76.482 | enter |
| L3-P07 | hold | 77.215 | 600 |
| L3-P07 | vtext | 77.824 | lf 30 |
| L3-P07 | hold | 78.573 | 400 |
| L3-P07 | vkey | 78.973 | enter |
| L3-P07 | hold | 79.684 | 400 |
| L3-P07 | vkey | 80.102 | ctrl+s |
| L3-P07 | hold | 80.794 | 1500 |
| L3-P08 | vhide | 82.298 |  |
| L3-P08 | hold | 82.673 | 300 |
| L3-P08 | clear | 82.982 | B |
| L3-P08 | type | 84.422 | B bash scripts/get_order.sh 1003 35 |
| L3-P08 | hold | 86.764 | 900 |
| L3-P08 | type | 87.681 | B echo $? 35 |
| L3-P08 | hold | 89.001 | 500 |
| L3-P08 | type | 89.5 | B bash scripts/get_order.sh 9999 35 |
| L3-P08 | hold | 91.863 | 900 |
| L3-P08 | type | 92.771 | B echo $? 35 |
| L3-P08 | hold | 94.07 | 500 |
| L3-P08 | type | 94.574 | B ls data 35 |
| L3-P08 | hold | 95.887 | 2600 |
| L3-P09 | vshow | 98.497 |  |
| L3-P09 | hold | 99.044 | 300 |
| L3-P09 | vclick | 99.358 | 500 450 |
| L3-P09 | hold | 99.961 | 200 |
| L3-P09 | vkey | 100.164 | ctrl+end |
| L3-P09 | hold | 100.899 | 400 |
| L3-P09 | vtext | 101.304 | code=$? 30 |
| L3-P09 | vkey | 102.229 | enter |
| L3-P09 | vtext | 102.965 | if [ $code -ne 0 ]; then 30 |
| L3-P09 | vkey | 104.448 | enter |
| L3-P09 | vtext | 105.183 |   echo "STOPPED: curl said $code" 30 |
| L3-P09 | vkey | 106.961 | enter |
| L3-P09 | vtext | 107.681 |   exit $code 30 |
| L3-P09 | vkey | 108.742 | enter |
| L3-P09 | vtext | 109.468 | fi 30 |
| L3-P09 | vkey | 110.21 | enter |
| L3-P09 | vtext | 110.937 | echo "Saved order $1" 30 |
| L3-P09 | vkey | 112.32 | enter |
| L3-P09 | hold | 113.04 | 300 |
| L3-P09 | vkey | 113.34 | ctrl+s |
| L3-P09 | hold | 114.042 | 1200 |
| L3-P10 | vhide | 115.268 |  |
| L3-P10 | hold | 115.603 | 300 |
| L3-P10 | clear | 115.903 | B |
| L3-P10 | type | 117.342 | B bash scripts/get_order.sh 1007 35 |
| L3-P10 | hold | 119.7 | 900 |
| L3-P10 | type | 120.617 | B bash scripts/get_order.sh 9999 35 |
| L3-P10 | hold | 123.008 | 900 |
| L3-P10 | type | 123.909 | B echo $? 35 |
| L3-P10 | hold | 125.223 | 2600 |
| L3-P12 | clear | 127.834 | B |
| L3-P12 | type | 129.271 | B curl -s -f -w "%{http_code}\n" http://localhost:8000/old 35 |
| L3-P12 | hold | 132.848 | 1200 |
| L3-P12 | type | 134.048 | B curl -s -f http://localhost:8000/old | python -m json.tool 35 |
| L3-P12 | hold | 137.704 | 1200 |
| L3-P12 | type | 138.903 | B echo $? 35 |
| L3-P12 | hold | 140.2 | 2600 |
| L3-P14 | clear | 142.812 | B |
| L3-P14 | type | 144.248 | B curl -s -f --retry 3 http://localhost:8000/busy 35 |
| L3-P14 | hold | 147.401 | 4500 |
| L3-P14 | focus | 151.902 | A |
| L3-P14 | hold | 152.315 | 3000 |
| L3-P15 | vshow | 155.319 |  |
| L3-P15 | hold | 155.851 | 300 |
| L3-P15 | vclick | 156.152 | 500 450 |
| L3-P15 | hold | 156.716 | 200 |
| L3-P15 | vkey | 156.92 | ctrl+g |
| L3-P15 | hold | 157.636 | 500 |
| L3-P15 | vtext | 158.149 | 2 30 |
| L3-P15 | vkey | 158.855 | enter |
| L3-P15 | hold | 159.573 | 400 |
| L3-P15 | vkey | 159.978 | home |
| L3-P15 | hold | 160.652 | 200 |
| L3-P15 | vkey | 160.867 | shift+right:10 |
| L3-P15 | hold | 161.883 | 200 |
| L3-P15 | vtext | 162.088 | curl -s -f --max-time 5 --retry 3 30 |
| L3-P15 | hold | 163.914 | 200 |
| L3-P15 | vkey | 164.113 | ctrl+s |
| L3-P15 | hold | 164.806 | 700 |
| L3-P15 | vhide | 165.51 |  |
| L3-P15 | hold | 165.855 | 200 |
| L3-P15 | type | 166.059 | B bash scripts/get_order.sh 1007 35 |
| L3-P15 | hold | 168.436 | 2600 |
| L3-P17 | clear | 171.057 | B |
| L3-P17 | type | 172.489 | B cp scripts/get_order.sh scripts/get_all.sh 35 |
| L3-P17 | hold | 175.384 | 600 |
| L3-P17 | vshow | 176 |  |
| L3-P17 | hold | 176.512 | 300 |
| L3-P17 | vclick | 176.822 | 500 450 |
| L3-P17 | hold | 177.393 | 200 |
| L3-P17 | vkey | 177.608 | ctrl+p |
| L3-P17 | hold | 178.402 | 600 |
| L3-P17 | vtext | 179.011 | get_all 30 |
| L3-P17 | hold | 179.916 | 500 |
| L3-P17 | vkey | 180.416 | enter |
| L3-P17 | hold | 181.15 | 1000 |
| L3-P17 | vkey | 182.149 | ctrl+g |
| L3-P17 | hold | 182.84 | 400 |
| L3-P17 | vtext | 183.259 | 2 30 |
| L3-P17 | vkey | 183.979 | enter |
| L3-P17 | hold | 184.714 | 300 |
| L3-P17 | vkey | 185.035 | home |
| L3-P17 | hold | 185.693 | 150 |
| L3-P17 | vkey | 185.842 | shift+end |
| L3-P17 | hold | 186.531 | 150 |
| L3-P17 | vtext | 186.691 | curl -s -f --max-time 5 --retry 3 -o "data/orders.json" "http://localhost:8000/orders" 30 |
| L3-P17 | hold | 190.111 | 300 |
| L3-P17 | vkey | 190.422 | ctrl+g |
| L3-P17 | hold | 191.12 | 400 |
| L3-P17 | vtext | 191.519 | 8 30 |
| L3-P17 | vkey | 192.217 | enter |
| L3-P17 | hold | 192.952 | 300 |
| L3-P17 | vkey | 193.267 | home |
| L3-P17 | hold | 193.915 | 150 |
| L3-P17 | vkey | 194.073 | shift+end |
| L3-P17 | hold | 194.775 | 150 |
| L3-P17 | vtext | 194.936 | echo "Saved all orders" 30 |
| L3-P17 | hold | 196.368 | 250 |
| L3-P17 | vkey | 196.618 | ctrl+s |
| L3-P17 | hold | 197.312 | 800 |
| L3-P17 | vkey | 198.13 | ctrl+w |
| L3-P17 | hold | 198.898 | 500 |
| L3-P17 | vhide | 199.402 |  |
| L3-P17 | hold | 199.73 | 200 |
| L3-P17 | type | 199.934 | B bash scripts/get_all.sh 35 |
| L3-P17 | hold | 201.977 | 1000 |
| L3-P17 | type | 202.976 | B python -m json.tool data/orders.json | grep order_id | wc -l 35 |
| L3-P17 | hold | 206.665 | 2500 |
| L3-P18 | runpy | 209.17 | camera_api.py |
| L3-P18 | hold | 209.202 | 1500 |
| L3-P18 | clear | 210.716 | B |
| L3-P18 | type | 212.171 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 214.797 | 4500 |
| L3-P18 | vshow | 219.304 |  |
| L3-P18 | hold | 219.84 | 300 |
| L3-P18 | vclick | 220.152 | 500 450 |
| L3-P18 | hold | 220.726 | 300 |
| L3-P18 | vkey | 221.026 | ctrl+g |
| L3-P18 | hold | 221.759 | 500 |
| L3-P18 | vtext | 222.258 | 2 30 |
| L3-P18 | vkey | 222.949 | enter |
| L3-P18 | hold | 223.681 | 400 |
| L3-P18 | vkey | 224.086 | home |
| L3-P18 | hold | 224.743 | 150 |
| L3-P18 | vkey | 224.897 | shift+end |
| L3-P18 | hold | 225.612 | 150 |
| L3-P18 | vtext | 225.771 | curl -s -f --max-time 5 --retry 3 -o "data/order_$1.json" "http://localhost:8000/orders/$1" 30 |
| L3-P18 | hold | 229.445 | 250 |
| L3-P18 | vkey | 229.695 | ctrl+s |
| L3-P18 | hold | 230.384 | 800 |
| L3-P18 | vhide | 231.2 |  |
| L3-P18 | hold | 231.515 | 200 |
| L3-P18 | clear | 231.731 | B |
| L3-P18 | type | 233.171 | B python scripts/check_api.py --part 2 35 |
| L3-P18 | hold | 235.796 | 4500 |
| L3-P19 | key | 240.305 | A ctrlc |
| L3-P19 | hold | 241.647 | 1500 |
| L3-P19 | type | 243.148 | B bash scripts/get_all.sh 35 |
| L3-P19 | hold | 245.192 | 1200 |
| L3-P19 | type | 246.392 | B echo $? 35 |
| L3-P19 | hold | 247.7 | 700 |
| L3-P19 | type | 248.41 | B ls data 35 |
| L3-P19 | hold | 249.692 | 3000 |
| L3-P01 | fitbox | 252.698 | B 3000 840 |
| L3-P01 | hold | 253.219 | 300 |
| L3-P01 | fitbox | 253.534 | A 120 1680 |
| L3-P01 | hold | 254.072 | 500 |
| L3-P01 | startapi | 254.576 |  |
| L3-P01 | hold | 256.617 | 1200 |
| L3-P01 | clear | 257.818 | A |
| L3-P01 | type | 259.263 | A bash scripts/get_order.sh 1007 35 |
| L3-P01 | hold | 261.598 | 1400 |
| L3-P01 | type | 263.005 | A bash scripts/get_order.sh 9999 35 |
| L3-P01 | hold | 265.282 | 3000 |
