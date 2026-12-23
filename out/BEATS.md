| beat | starts at (s) | lines |
|---|---|---|
| L2-07 | 4.078 | python scripts/make_orders.py |
| L2-10 | 9.003 | ls inbox ; head -n 3 inbox/orders_2014-09-07.csv |
| L2-14 | 16.417 | ls inbox/orders_2014-09-*.csv |
| L2-17 | 21.327 | ls data ; mv inbox/*.csv data/ ; ls inbox ; ls data |
| L2-19 | 32.729 | grep CA-2014-109759 data/*.csv |
| L2-22 | 37.657 | grep cancelled data/orders_2014-09-07.csv ; grep Cancelled data/orders_2014-09-07.csv ; grep -i cancelled data/orders_2014-09-07.csv |
| L2-25 | 49.366 | ls data | wc -l |
| L2-26 | 53.783 | grep Cancelled data/orders_2014-09-*.csv | wc -l |
| L2-27 | 59.281 | grep Paid data/orders_2014-09-*.csv | wc -l ; grep CA- data/orders_2014-09-*.csv | wc -l |
| L2-31 | 67.984 | grep -h Cancelled data/*.csv | head -n 3 ; grep -h Cancelled data/*.csv | cut -d , -f 2 | head -n 3 |
| L2-34 | 77.013 | grep -h Cancelled data/*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 ; grep CA- data/orders_2014-11-28.csv | wc -l |
| L2-37 | 87.028 | grep -h Cancelled data/*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 > logs/answers.txt ; cat logs/answers.txt ; grep Cancelled data/orders_2014-09-*.csv | wc -l >> logs/answers.txt ; cat logs/answers.txt |
| L2-38 | 103.735 | cp data/orders_2014-09-07.csv logs/test.csv ; wc -l logs/test.csv ; sort logs/test.csv > logs/test.csv ; wc -l logs/test.csv |
| L2-41 | 117.392 | grep Cancelled data/orders_2014-12-*.csv | wc -l ; grep -h Cancelled data/orders_2014-12-*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 |
| L2-42 | 128.037 | python scripts/check_work.py |
