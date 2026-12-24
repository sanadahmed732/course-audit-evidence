| beat | starts at (s) | lines |
|---|---|---|
| a_cd | 7.095 | cd 02 @800 |
| q26a | 16.232 | cat data/orders_2014-09-*.csv | grep Cancelled | wc -l @6000 |
| q26b | 31.984 | grep -c Cancelled data/orders_2014-09-*.csv | wc -l @6000 |
| q41a | 47.646 | cat data/orders_2014-12-*.csv | grep Cancelled | wc -l @6000 |
| q41b | 63.346 | grep Cancelled data/orders_2014-12-*.csv | wc -l @6000 |
| qp01a | 78.912 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| qp01b | 94.754 | sh scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| qp05a | 110.556 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| q34b | 126.414 | grep CA- data/orders_2014-11-28.csv | wc -l @6000 |
