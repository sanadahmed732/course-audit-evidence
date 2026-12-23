| beat | starts at (s) | lines |
|---|---|---|
| L2-2P01 | 4.042 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv |
| L2-2P02 | 9.905 | find . -name "*.txt" ; less data/orders_2014-11-28.csv |
| L2-2P03 | 17.532 | grep Cancelled data/orders_2014-09-07.csv ; echo $? ; grep Refunded data/orders_2014-09-07.csv ; echo $? ; grep Cancelled data/no_file.csv ; echo $? |
| L2-2P08 | 35.819 | bash scripts/count_cancelled.sh data/orders_2014-13-01.csv ; echo $? |
| L2-2P10 | 43.899 | ls -go logs/answers.txt ; chmod u-w logs/answers.txt ; echo test >> logs/answers.txt ; chmod u+w logs/answers.txt |
