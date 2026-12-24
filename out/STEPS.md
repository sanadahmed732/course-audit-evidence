| beat | verb | at (s) | args |
|---|---|---|---|
| L3-P19Q | clear | 3.84 | A |
| L3-P19Q | type | 5.29 | A mkdir -p /c/course/03/scripts /c/course/03/logs && cp ~/Downloads/orders_api.py ~/Downloads/check_api.py /c/course/03/scripts/ && cd /c/course/03 10 |
| L3-P19Q | hold | 8.533 | 2500 |
| L3-P19Q | kill8000 | 11.038 |  |
| L3-P19Q | type | 11.56 | A python scripts/orders_api.py 15 |
| L3-P19Q | hold | 12.995 | 3000 |
| L3-P19Q | launchB | 15.997 |  |
| L3-P19Q | clear | 17.913 | B |
| L3-P19Q | type | 19.338 | B cd /c/course/03 15 |
| L3-P19Q | hold | 20.614 | 800 |
| L3-P19Q | type | 21.423 | B echo A4; echo hi | wc -l; echo B4 18 |
| L3-P19Q | hold | 23.416 | 3500 |
| L3-P19Q | type | 26.918 | B echo A1; curl -s http://localhost:8000/orders | grep -c ''; echo B1 18 |
| L3-P19Q | hold | 29.857 | 4000 |
| L3-P19Q | type | 33.869 | B echo A2; curl -s http://localhost:8000/orders | grep -o order_id | grep -c ''; echo B2 18 |
| L3-P19Q | hold | 37.321 | 4000 |
| L3-P19Q | type | 41.332 | B echo A3; curl -s http://localhost:8000/orders | python -c "import sys; print(sys.stdin.read().count('order_id'))"; echo B3 18 |
| L3-P19Q | hold | 45.944 | 4500 |
| L3-P19Q | type | 50.458 | B echo A5; curl -s http://localhost:8000/orders | grep -o order_id | sort | uniq -c; echo B5 18 |
| L3-P19Q | hold | 54.081 | 4500 |
