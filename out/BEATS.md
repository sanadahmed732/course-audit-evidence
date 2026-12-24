| beat | starts at (s) | lines |
|---|---|---|
| a_cd | 7.147 | cd 02 @800 |
| 25_count_files | 15.379 | ls data | wc -l @6000 |
| 26_count_cancelled | 28.924 | grep Cancelled data/orders_2014-09-*.csv | wc -l @6000 |
| 27a_paid | 43.535 | grep Paid data/orders_2014-09-*.csv | wc -l @6000 |
| 27b_rest | 57.957 | grep CA- data/orders_2014-09-*.csv | wc -l @6000 |
| 34a_days | 72.443 | grep -h Cancelled data/*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @6000 |
| 34b_total | 88.161 | grep CA- data/orders_2014-11-28.csv | wc -l @6000 |
| 41a_wc | 102.635 | grep Cancelled data/orders_2014-12-*.csv | wc -l @6000 |
| 41b_days | 117.161 | grep -h Cancelled data/orders_2014-12-*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @6000 |
| 2-P01_run | 133.39 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| 2-P03_a | 148.289 | grep Cancelled data/orders_2014-09-07.csv @4000 |
| 2-P03_b | 160.685 | echo $? @4000 |
| 2-P03_c | 172.009 | grep Cancelled data/no_file.csv @4000 |
| 2-P03_d | 184.042 | echo $? @4000 |
| 2-P07_a | 195.369 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| 2-P07_b | 210.311 | bash scripts/count_cancelled.sh data/orders_2014-09-07.csv @6000 |
| 2-P15_a | 225.245 | bash scripts/count_paid.sh data/orders_2014-12-03.csv @6000 |
| 2-P15_b | 239.987 | bash scripts/count_paid.sh data/wrong.csv @6000 |
| 2-P15_c | 254.385 | echo $? @6000 |
