| beat | verb | at (s) | args |
|---|---|---|---|
| L3-PRB | clear | 3.836 | A |
| L3-PRB | type | 5.286 | A mkdir -p /c/course/03/scripts && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 |
| L3-PRB | hold | 8.263 | 2500 |
| L3-PRB | kill8000 | 10.763 |  |
| L3-PRB | type | 11.546 | A python scripts/orders_api.py 15 |
| L3-PRB | hold | 13.079 | 3000 |
| L3-PRB | launchB | 16.08 |  |
| L3-PRB | clear | 17.96 | B |
| L3-PRB | type | 19.386 | B cd /c/course/03 15 |
| L3-PRB | hold | 20.641 | 1500 |
| L3-PRB | type | 22.15 | B echo P0; curl -s http://localhost:8000/orders | python -m json.tool | grep order_id | wc -l; echo ENDP0 18 |
| L3-PRB | hold | 26.158 | 5000 |
| L3-PRB | type | 31.16 | B echo P1; curl -s http://localhost:8000/orders | python -m json.tool | grep -c order_id; echo ENDP1 18 |
| L3-PRB | hold | 35.082 | 5000 |
| L3-PRB | type | 40.093 | B echo P2; curl -s http://localhost:8000/orders | python -c "import json,sys; print(len(json.load(sys.stdin)))"; echo ENDP2 18 |
| L3-PRB | hold | 44.673 | 5000 |
| L3-PRB | type | 49.673 | B echo P3; curl -s http://localhost:8000/orders | grep -o order_id | wc -l; echo ENDP3 18 |
| L3-PRB | hold | 53.206 | 5000 |
| L3-PRB | type | 58.21 | B echo P4; curl -s http://localhost:8000/orders | python -m json.tool > j.txt; grep -c order_id j.txt; echo ENDP4 18 |
| L3-PRB | hold | 62.598 | 5000 |
| L3-PRB | type | 67.599 | B echo P5; type grep wc python; echo ENDP5 18 |
| L3-PRB | hold | 69.849 | 4000 |
