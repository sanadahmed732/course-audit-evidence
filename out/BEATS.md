| beat | starts at (s) | lines |
|---|---|---|
| L2-2P15 | 7.059 | open:C:/course/02/scripts/count_paid.sh ; wait:1500 ; key:^g ; type:6 ; key:{ENTER} ; key:{HOME} ; key:{RIGHT} ; key:{RIGHT} ; key:{RIGHT} ; key:{RIGHT} ; key:{RIGHT} ; key:^+{RIGHT} ; type:Paid ; key:^s ; wait:1500 ; bash scripts/count_paid.sh data/orders_2014-12-03.csv ; bash scripts/count_paid.sh data/wrong.csv ; echo $? |
