| beat | starts at (s) | lines |
|---|---|---|
| 06_make_folders | 7.149 | cd /c/course @1200 ; mkdir 02 @1600 ; cd 02 @1000 ; mkdir inbox data scripts logs @1800 ; ls @3500 |
| _stage_scripts | 49.193 | cp /c/course/02scripts/count_cancelled.sh /c/course/02scripts/count_paid.sh /c/course/02scripts/count_cancelled_guarded.sh /c/course/02scripts/make_orders.py /c/course/02scripts/check_work.py scripts/ @1500 |
| 07_make_files | 66.86 | cp ../make_orders.py ../check_work.py scripts/ @1800 ; ls scripts @1800 ; python scripts/make_orders.py @4200 |
| 17_move_all | 97.78 | ls data @1200 ; mv inbox/*.csv data/ @1800 ; ls inbox @1400 ; ls data @3600 |
| DIAG_wc | 132.869 | echo hi | wc -l @4000 ; echo hi | /usr/bin/wc -l @4000 ; type wc @3000 ; grep Cancelled data/orders_2014-09-*.csv | wc -l @6000 ; grep Cancelled data/orders_2014-09-*.csv | /usr/bin/wc -l @6000 |
