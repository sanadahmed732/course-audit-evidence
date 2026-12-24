| beat | starts at (s) | lines |
|---|---|---|
| 06_make_folders | 7.091 | cd /c/course @1200 ; mkdir 02 @1600 ; cd 02 @1000 ; mkdir inbox data scripts logs @1800 ; ls @3500 |
| 07_make_files | 33.193 | cp make_orders.py check_work.py 02/scripts/ @1800 ; ls 02/scripts @1800 ; cd 02 @900 ; python scripts/make_orders.py @4200 |
| 10_look_inside | 57.824 | ls inbox @2600 ; head -n 3 inbox/orders_2014-09-07.csv @4800 |
| 14_try_pattern | 75.556 | ls inbox/orders_2014-09-*.csv @4200 |
| 17_move_all | 87.478 | ls data @1200 ; mv inbox/*.csv data/ @1800 ; ls inbox @1400 ; ls data @3600 |
| 19_find_order | 109.845 | grep CA-2014-109759 data/*.csv @5000 |
| 22_try_case | 122.58 | grep cancelled data/orders_2014-09-07.csv @1800 ; grep Cancelled data/orders_2014-09-07.csv @2400 ; grep -i cancelled data/orders_2014-09-07.csv @3000 |
