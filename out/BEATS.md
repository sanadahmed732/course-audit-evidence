| beat | starts at (s) | lines |
|---|---|---|
| L2-07 | 4.052 | python scripts/make_orders.py @14000 |
| L2-10 | 22.986 | ls inbox @4100 ; head -n 3 inbox/orders_2014-09-07.csv @4100 |
| L2-14 | 38.68 | ls inbox/orders_2014-09-*.csv @11600 |
| L2-17 | 55.185 | ls data @1800 ; mv inbox/*.csv data/ @1800 ; ls inbox @1800 ; ls data @1800 |
| L2-19 | 73.819 | grep CA-2014-109759 data/*.csv @12000 |
| L2-22 | 90.765 | grep cancelled data/orders_2014-09-07.csv @2200 ; grep Cancelled data/orders_2014-09-07.csv @2200 ; grep -i cancelled data/orders_2014-09-07.csv @2200 |
| L2-25 | 109.407 | ls data | wc -l @15600 |
| L2-26 | 129.503 | grep Cancelled data/orders_2014-09-*.csv | wc -l @12800 |
| L2-27 | 147.832 | grep Paid data/orders_2014-09-*.csv | wc -l @5000 ; grep CA- data/orders_2014-09-*.csv | wc -l @5000 |
| L2-31 | 166.568 | grep -h Cancelled data/*.csv | head -n 3 @4400 ; grep -h Cancelled data/*.csv | cut -d , -f 2 | head -n 3 @4400 |
| L2-34 | 184.448 | grep -h Cancelled data/*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @6000 ; grep CA- data/orders_2014-11-28.csv | wc -l @6000 |
| L2-37 | 206.464 | grep -h Cancelled data/*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 > logs/answers.txt @500 ; cat logs/answers.txt @500 ; grep Cancelled data/orders_2014-09-*.csv | wc -l >> logs/answers.txt @500 ; cat logs/answers.txt @500 |
| L2-38 | 225.181 | cp data/orders_2014-09-07.csv logs/test.csv @600 ; wc -l logs/test.csv @600 ; sort logs/test.csv > logs/test.csv @600 ; wc -l logs/test.csv @600 |
| L2-41 | 241.286 | grep Cancelled data/orders_2014-12-*.csv | wc -l @3000 ; grep -h Cancelled data/orders_2014-12-*.csv | cut -d , -f 2 | sort | uniq -c | sort -rn | head -n 3 @3000 |
| L2-42 | 257.905 | python scripts/check_work.py @9300 |
