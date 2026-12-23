| beat | starts at (s) | lines |
|---|---|---|
| L2-2P03 | 4.047 | grep Cancelled data/orders_2014-09-07.csv ; echo $? ; grep Refunded data/orders_2014-09-07.csv ; echo $? ; grep Cancelled data/no_file.csv ; echo $? |
| L2-2P08 | 22.33 | bash scripts/count_cancelled.sh data/orders_2014-13-01.csv ; echo $? |
| L2-2P10 | 30.395 | ls -go logs/answers.txt ; chmod u-w logs/answers.txt ; echo test >> logs/answers.txt ; chmod u+w logs/answers.txt |
