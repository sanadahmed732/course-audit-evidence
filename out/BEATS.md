| beat | starts at (s) | lines |
|---|---|---|
| 07_make_files | 7.09 | cp ../make_orders.py ../check_work.py scripts/ @1800 ; ls scripts @2200 ; python scripts/make_orders.py @4500 |
| 31_try_cut | 29.466 | grep -h Cancelled data/*.csv | head -n 3 @10000 ; grep -h Cancelled data/*.csv | cut -d , -f 2 | head -n 3 @7000 |
| 34_worst_day | 58.242 | grep -h Cancelled data/*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @12000 ; grep CA- data/orders_2014-11-28.csv | wc -l @5000 |
| 41_solution | 88.105 | grep Cancelled data/orders_2014-12-*.csv | wc -l @10000 ; grep -h Cancelled data/orders_2014-12-*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @7000 |
