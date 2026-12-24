| beat | starts at (s) | lines |
|---|---|---|
| a_cd | 9.402 | cd 02 @800 |
| 07_make_files | 17.293 | cp ../make_orders.py ../check_work.py scripts/ @2500 ; ls scripts @3000 ; python scripts/make_orders.py @5000 |
| b_stage | 41.592 | mv inbox/*.csv data/ @2000 ; cp /c/course/stage/count_cancelled.sh /c/course/stage/count_paid.sh scripts/ @1500 ; ls scripts @2000 |
| 26_count_cancelled | 61.505 | grep Cancelled data/orders_2014-09-*.csv | wc -l @10000 |
| 2-P01_open_short | 79.852 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @9000 |
| 2-P07_any_file | 97.504 | cat scripts/count_cancelled.sh @5000 ; bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @7000 ; bash scripts/count_cancelled.sh data/orders_2014-09-07.csv @7000 |
| 2-P09_stop_loudly | 132.111 | cp /c/course/stage/count_cancelled_guarded.sh scripts/count_cancelled.sh @1200 ; cat scripts/count_cancelled.sh @6000 ; bash scripts/count_cancelled.sh data/wrong.csv @7000 ; echo $? @3500 ; bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @7000 |
| 2-P15_script_answer | 178.734 | cat scripts/count_paid.sh @5000 ; bash scripts/count_paid.sh data/orders_2014-12-03.csv @8000 ; bash scripts/count_paid.sh data/wrong.csv @7000 ; echo $? @3500 |
| 31_try_cut | 219.291 | grep -h Cancelled data/*.csv | head -n 3 @9000 ; grep -h Cancelled data/*.csv | cut -d , -f 2 | head -n 3 @7000 |
| 34_worst_day | 247.201 | grep -h Cancelled data/*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @10000 ; grep CA- data/orders_2014-11-28.csv | wc -l @5000 |
| 41_solution | 275.082 | grep Cancelled data/orders_2014-12-*.csv | wc -l @9000 ; grep -h Cancelled data/orders_2014-12-*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @7000 |
