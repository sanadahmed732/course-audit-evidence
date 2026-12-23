| beat | starts at (s) | lines |
|---|---|---|
| L2-2P05 | 7.083 | open:C:/course/02/scripts/count_cancelled.sh ; wait:2500 ; click:1740:1060 ; wait:1800 ; key:{ENTER} ; wait:1500 ; type:#!/usr/bin/env bash
 ; type:grep Cancelled data/orders_2014-11-28.csv | wc -l
 ; key:^s ; wait:2500 ; bash scripts/count_cancelled.sh |
