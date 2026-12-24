| beat | starts at (s) | lines |
|---|---|---|
| a_cd | 7.117 | cd 02 @800 |
| 26_count_cancelled | 15.02 | grep Cancelled data/orders_2014-09-*.csv | wc -l @6000 ; grep Cancelled data/orders_2014-09-*.csv | wc -l @9000 |
| 31_try_cut | 42.053 | grep -h Cancelled data/*.csv | head -n 3 @6000 ; grep -h Cancelled data/*.csv | head -n 3 @8000 ; grep -h Cancelled data/*.csv | cut -d , -f 2 | head -n 3 @8000 |
| 41_solution | 79.342 | grep Cancelled data/orders_2014-12-*.csv | wc -l @6000 ; grep Cancelled data/orders_2014-12-*.csv | wc -l @8000 ; grep -h Cancelled data/orders_2014-12-*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @8000 |
| 2-P07_any_file | 118.528 | cat scripts/count_cancelled.sh @5000 ; bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 ; bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @8000 ; bash scripts/count_cancelled.sh data/orders_2014-09-07.csv @8000 |
