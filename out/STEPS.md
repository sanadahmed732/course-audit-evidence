| beat | verb | at (s) | args |
|---|---|---|---|
| L3P2-X | clear | 3.842 | A |
| L3P2-X | type | 5.321 | A mkdir -p /c/course/03/scripts /c/course/03/data && cd /c/course/03 10 |
| L3P2-X | hold | 7.343 | 1000 |
| L3P2-X | clear | 8.35 | B |
| L3P2-X | type | 9.808 | B cd /c/course/03 12 |
| L3P2-X | hold | 11.012 | 600 |
| L3P2-X | prep | 11.616 | New-Item -ItemType File -Force 'C:\course\03\scripts\get_order.sh' | Out-Null |
| L3P2-X | launchV | 12.052 | C:\course\03 |
| L3P2-X | hold | 17.959 | 2500 |
| L3P2-X | vkey | 20.46 | ctrl+p |
| L3P2-X | hold | 21.25 | 800 |
| L3P2-X | vtext | 22.059 | get_order |
| L3P2-X | hold | 23.067 | 800 |
| L3P2-X | vkey | 23.868 | enter |
| L3P2-X | hold | 24.602 | 1500 |
| L3P2-X | vtext | 26.112 | #!/usr/bin/env bash |
| L3P2-X | vkey | 27.462 | enter |
| L3P2-X | vtext | 28.194 | curl -s -f -o "data/order_$1.json" "http://localhost:8000/orders/$1" |
| L3P2-X | vkey | 31.37 | enter |
| L3P2-X | hold | 32.101 | 500 |
| L3P2-X | vkey | 32.602 | ctrl+s |
| L3P2-X | hold | 33.289 | 1500 |
| L3P2-X | vkey | 34.799 | ctrl+shift+p |
| L3P2-X | hold | 35.756 | 800 |
| L3P2-X | vtext | 36.58 | end of line |
| L3P2-X | hold | 37.742 | 800 |
| L3P2-X | vkey | 38.566 | enter |
| L3P2-X | hold | 39.288 | 800 |
| L3P2-X | vtext | 40.105 | lf |
| L3P2-X | hold | 40.85 | 500 |
| L3P2-X | vkey | 41.364 | enter |
| L3P2-X | hold | 42.086 | 600 |
| L3P2-X | vkey | 42.698 | ctrl+s |
| L3P2-X | hold | 43.411 | 1200 |
| L3P2-X | vkey | 44.616 | ctrl+g |
| L3P2-X | hold | 45.394 | 700 |
| L3P2-X | vtext | 46.095 | 2 |
| L3P2-X | vkey | 46.789 | enter |
| L3P2-X | hold | 47.507 | 700 |
| L3P2-X | vkey | 48.219 | home |
| L3P2-X | hold | 48.869 | 400 |
| L3P2-X | vkey | 49.27 | shift+right:8 |
| L3P2-X | hold | 50.24 | 400 |
| L3P2-X | vtext | 50.641 | curl -s |
| L3P2-X | hold | 51.573 | 600 |
| L3P2-X | vkey | 52.18 | ctrl+s |
| L3P2-X | hold | 52.863 | 1200 |
| L3P2-X | vhide | 54.084 |  |
| L3P2-X | hold | 54.416 | 600 |
