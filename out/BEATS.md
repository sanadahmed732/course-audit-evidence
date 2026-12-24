| beat | starts at (s) | lines |
|---|---|---|
| 06_make_folders | 7.154 | cd /c/course @1200 ; mkdir 02 @1600 ; cd 02 @1000 ; mkdir inbox data scripts logs @1800 ; ls @3500 |
| _stage_scripts | 49.247 | cp /c/course/02scripts/count_cancelled.sh /c/course/02scripts/count_paid.sh /c/course/02scripts/count_cancelled_guarded.sh /c/course/02scripts/make_orders.py /c/course/02scripts/check_work.py scripts/ @1500 |
| 07_make_files | 66.936 | cp ../make_orders.py ../check_work.py scripts/ @1800 ; ls scripts @1800 ; python scripts/make_orders.py @4200 |
| 17_move_all | 97.957 | ls data @1200 ; mv inbox/*.csv data/ @1800 ; ls inbox @1400 ; ls data @3600 |
| DIAG2 | 133.007 | ls data/orders_2014-09-*.csv @5000 ; grep Cancelled data/orders_2014-09-07.csv | wc -l @6000 ; grep -c Cancelled data/orders_2014-09-07.csv @5000 ; grep Cancelled data/orders_2014-09-*.csv > /tmp/g.txt; echo rc=$?; wc -l /tmp/g.txt @7000 ; cat /tmp/g.txt | wc -l @5000 |
