| beat | starts at (s) | lines |
|---|---|---|
| P08_SNOW | 7.582 | termfocus ; wait:500 ; psql -d star -f snow.sql ; python draw_star.py snow.fact_sales ; "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --no-first-run --no-default-browser-check --new-window "file:///C:/course/26/shop-star/star.html" & |
| P08_JOINS | 86.599 | termfocus ; wait:700 ; grep -c JOIN by_star.sql by_snow.sql ; psql -d star -f by_star.sql ; psql -d star -f by_snow.sql |
