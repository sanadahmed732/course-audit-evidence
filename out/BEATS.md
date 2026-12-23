| beat | starts at (s) | lines |
|---|---|---|
| L2-2P05D | 7.125 | open:C:/course/02/scripts/count_cancelled.sh ; wait:1500 ; type:#!/usr/bin/env bash
 ; type:grep Cancelled data/orders_2014-11-28.csv | wc -l
 ; key:^s ; wait:2500 ; key:^w ; wait:1500 ; open:C:/course/02/scripts/count_cancelled.sh ; wait:2500 |
