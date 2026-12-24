| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P15 | clear | 3.83 | A |
| L3-P15 | type | 5.278 | A mkdir -p /c/course/03/scripts /c/course/03/logs && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 |
| L3-P15 | hold | 8.541 | 2500 |
| L3-P15 | kill8000 | 11.047 |  |
| L3-P15 | type | 11.745 | A python scripts/orders_api.py 15 |
| L3-P15 | hold | 13.222 | 3000 |
| L3-P15 | launchB | 16.223 |  |
| L3-P15 | clear | 18.127 | B |
| L3-P15 | type | 19.577 | B cd /c/course/03 15 |
| L3-P15 | hold | 20.827 | 1500 |
| L3-P15 | clear | 22.328 | B |
| L3-P15 | hold | 23.783 | 800 |
| L3-P15 | type | 24.59 | B curl -s http://localhost:8000/orders | python -m json.tool | grep -o order_id | /usr/bin/wc -l 26 |
| L3-P15 | hold | 28.548 | 7000 |
| L3-P16 | clear | 35.584 | B |
| L3-P16 | hold | 37.04 | 800 |
| L3-P16 | type | 37.864 | B curl -s http://localhost:8000/orders | grep -o order_id | /usr/bin/wc -l 26 |
| L3-P16 | hold | 41.122 | 7000 |
| L3-P17 | clear | 48.152 | B |
| L3-P17 | hold | 49.573 | 800 |
| L3-P17 | type | 50.391 | B curl -s http://localhost:8000/orders | python -m json.tool | grep -o order_id | wc -l 26 |
| L3-P17 | hold | 54.073 | 7000 |
