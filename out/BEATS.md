| beat | starts at (s) | lines |
|---|---|---|
| a_cd | 7.095 | cd 02 @800 |
| 26_count_cancelled | 15.34 | grep Cancelled data/orders_2014-09-*.csv | wc -l @7000 |
| 27_count_the_rest | 31.033 | grep Paid data/orders_2014-09-*.csv | wc -l @6000 ; grep CA- data/orders_2014-09-*.csv | wc -l @8000 |
| 31_try_cut | 57.168 | grep -h Cancelled data/*.csv | head -n 3 @6000 ; grep -h Cancelled data/*.csv | cut -d , -f 2 | head -n 3 @8000 |
| 41_solution | 84.805 | grep Cancelled data/orders_2014-12-*.csv | wc -l @6000 ; grep -h Cancelled data/orders_2014-12-*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @8000 |
| 2-P07_any_file | 113.538 | cat scripts/count_cancelled.sh @5000 ; bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 ; bash scripts/count_cancelled.sh data/orders_2014-09-07.csv @8000 |
| 2-P09_stop_loudly | 150.018 | cp /c/course/stage/count_cancelled_guarded.sh scripts/count_cancelled.sh @1500 ; cat scripts/count_cancelled.sh @6000 ; bash scripts/count_cancelled.sh data/wrong.csv @7000 ; echo $? @4000 ; bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @7000 |
| 2-P15_script_answer | 202.556 | cat scripts/count_paid.sh @5000 ; bash scripts/count_paid.sh data/orders_2014-12-03.csv @8000 ; bash scripts/count_paid.sh data/wrong.csv @7000 ; echo $? @5000 |
