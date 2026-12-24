| beat | starts at (s) | lines |
|---|---|---|
| a_cd | 7.101 | cd 02 @800 |
| 25_count_files | 16.434 | ls data | wc -l @6000 |
| 26_count_cancelled | 31.163 | grep Cancelled data/orders_2014-09-*.csv | wc -l @6000 |
| 27a_paid | 46.918 | grep Paid data/orders_2014-09-*.csv | wc -l @6000 |
| 27b_rest | 62.457 | grep CA- data/orders_2014-09-*.csv | wc -l @6000 |
| 34a_days | 78.02 | grep -h Cancelled data/*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @6000 |
| 34b_total | 94.87 | grep CA- data/orders_2014-11-28.csv | wc -l @6000 |
| 41a_wc | 110.499 | grep Cancelled data/orders_2014-12-*.csv | wc -l @6000 |
| 41b_days | 126.261 | grep -h Cancelled data/orders_2014-12-*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @6000 |
| 2-P01_run | 143.597 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| 2-P03_a | 159.625 | grep Cancelled data/orders_2014-09-07.csv @4000 |
| 2-P03_b | 173.145 | echo $? @4000 |
| 2-P03_c | 185.562 | grep Cancelled data/no_file.csv @4000 |
| 2-P03_d | 198.749 | echo $? @4000 |
| 2-P07_a | 211.213 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| 2-P07_b | 227.273 | bash scripts/count_cancelled.sh data/orders_2014-09-07.csv @6000 |
| 2-P15_a | 243.405 | bash scripts/count_paid.sh data/orders_2014-12-03.csv @6000 |
| 2-P15_b | 259.32 | bash scripts/count_paid.sh data/wrong.csv @6000 |
| 2-P15_c | 274.843 | echo $? @6000 |
| 27c_paid2 | 289.305 | grep Paid data/orders_2014-09-*.csv | wc -l @6000 |
| 41c_wc2 | 304.903 | grep Cancelled data/orders_2014-12-*.csv | wc -l @6000 |
