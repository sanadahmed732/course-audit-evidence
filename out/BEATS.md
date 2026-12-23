| beat | starts at (s) | lines |
|---|---|---|
| L2-2P07 | 11.581 | open:C:/course/02/scripts/count_cancelled.sh ; wait:1500 ; key:^g ; type:2 ; key:{ENTER} ; key:{HOME} ; key:+{END} ; type:grep Cancelled "$1" | wc -l ; key:^s ; wait:1500 ; bash scripts/count_cancelled.sh data/orders_2014-11-28.csv ; bash scripts/count_cancelled.sh data/orders_2014-09-07.csv |
| L2-2P09 | 61.823 | key:^g ; type:1 ; key:{ENTER} ; key:{END} ; key:{ENTER} ; type:if [ ! -f "$1" ]; then
 ; type:  echo "File not found: $1"
 ; type:  exit 2
 ; type:fi ; key:^s ; wait:1500 ; bash scripts/count_cancelled.sh data/orders_2014-13-01.csv ; echo $? ; bash scripts/count_cancelled.sh data/orders_2014-11-28.csv |
