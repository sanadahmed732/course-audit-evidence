| beat | starts at (s) | lines |
|---|---|---|
| a_cd | 7.132 | cd 02 @800 |
| 25_count_files | 16.636 | ls data | wc -l @6000 |
| p10_head | 31.476 | head -n 3 data/orders_2014-11-28.csv @6000 |
| 26_count_cancelled | 47.154 | grep Cancelled data/orders_2014-09-*.csv | wc -l @6000 |
| 27a_paid | 63.087 | grep Paid data/orders_2014-09-*.csv | wc -l @6000 |
| 27b_rest | 78.815 | grep CA- data/orders_2014-09-*.csv | wc -l @6000 |
| 34a_days | 94.496 | grep -h Cancelled data/*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @6000 |
| 34b_total | 111.458 | grep CA- data/orders_2014-11-28.csv | wc -l @6000 |
| 41a_wc | 127.159 | grep Cancelled data/orders_2014-12-*.csv | wc -l @6000 |
| 41b_days | 143.027 | grep -h Cancelled data/orders_2014-12-*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @6000 |
| 2-P01_run | 160.481 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| 2-P03_a | 176.642 | grep Cancelled data/orders_2014-09-07.csv @4000 |
| 2-P03_b | 190.261 | echo $? @4000 |
| 2-P03_c | 202.81 | grep Cancelled data/no_file.csv @4000 |
| 2-P03_d | 216.118 | echo $? @4000 |
| 2-P05_run | 228.665 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| 2-P07_a | 244.83 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| 2-P07_b | 261.037 | bash scripts/count_cancelled.sh data/orders_2014-09-07.csv @6000 |
| p09_a | 277.212 | cp /c/course/stage/count_cancelled_guarded.sh scripts/count_cancelled.sh @6000 |
| p09_b | 293.792 | cat scripts/count_cancelled.sh @6000 |
| p09_c | 309.037 | bash scripts/count_cancelled.sh data/wrong.csv @6000 |
| p09_d | 324.825 | echo $? @6000 |
| p09_e | 339.384 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| p09_f | 355.562 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| 2-P15_a | 371.806 | bash scripts/count_paid.sh data/orders_2014-12-03.csv @6000 |
| 2-P15_b | 387.924 | bash scripts/count_paid.sh data/wrong.csv @6000 |
| 2-P15_c | 403.581 | echo $? @6000 |
| 27c_paid2 | 418.203 | grep Paid data/orders_2014-09-*.csv | wc -l @6000 |
| 41c_wc2 | 433.907 | grep Cancelled data/orders_2014-12-*.csv | wc -l @6000 |
