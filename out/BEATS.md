| beat | starts at (s) | lines |
|---|---|---|
| a_cd | 7.097 | cd 02 @800 |
| 25_count_files | 16.501 | ls data | wc -l @6000 |
| 26_count_cancelled | 31.302 | grep Cancelled data/orders_2014-09-*.csv | wc -l @6000 |
| 27a_paid | 47.059 | grep Paid data/orders_2014-09-*.csv | wc -l @6000 |
| 27b_rest | 62.79 | grep CA- data/orders_2014-09-*.csv | wc -l @6000 |
| 34a_days | 78.344 | grep -h Cancelled data/*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @6000 |
| 34b_total | 95.289 | grep CA- data/orders_2014-11-28.csv | wc -l @6000 |
| 41a_wc | 110.891 | grep Cancelled data/orders_2014-12-*.csv | wc -l @6000 |
| 41b_days | 126.638 | grep -h Cancelled data/orders_2014-12-*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @6000 |
| 2-P01_run | 144.038 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| 2-P03_a | 160.146 | grep Cancelled data/orders_2014-09-07.csv @4000 |
| 2-P03_b | 173.688 | echo $? @4000 |
| 2-P03_c | 186.18 | grep Cancelled data/no_file.csv @4000 |
| 2-P03_d | 199.396 | echo $? @4000 |
| 2-P07_a | 211.908 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| 2-P07_b | 228.015 | bash scripts/count_cancelled.sh data/orders_2014-09-07.csv @6000 |
| 2-P15_a | 244.115 | bash scripts/count_paid.sh data/orders_2014-12-03.csv @6000 |
| 2-P15_b | 260.05 | bash scripts/count_paid.sh data/wrong.csv @6000 |
| 2-P15_c | 275.572 | echo $? @6000 |
| 27c_paid2 | 290.046 | grep Paid data/orders_2014-09-*.csv | wc -l @6000 |
| 41c_wc2 | 305.687 | grep Cancelled data/orders_2014-12-*.csv | wc -l @6000 |
