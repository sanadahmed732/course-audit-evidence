| beat | starts at (s) | lines |
|---|---|---|
| 03_MAKE_PROJECT_C3 | 7.804 | termfocus ; wait:500 ; mkdir 29 ; mv start_spec.py check_spec.py 29/ ; cd 29 ; python start_spec.py ; cd shop-spec ; git init -b main ; source ../../17/shop-db/pg.env ; psql -c "CREATE DATABASE delivery" ; psql -d delivery -f tables.sql ; ls |
| 05_WHAT_COUNTS_C5 | 84.468 | termfocus ; wait:500 ; psql -d delivery -f sales.sql |
| 06_WRITE_MEANING_C6 | 145.677 | wait:600 ; open:spec.md ; key:^{END} ; typeat:leave it empty ; typeat:- question: How much did each branch sell each week? ; typeat:- decision: Every Saturday the owner sends more stock to the branch that sold the most. ; typeat:- reader: the owner ; typeat:- metric: sales, the amount of the orders that are not cancelled ; typeat:- excludes: cancelled orders, refunds and delivery fees ; typeat:- unit: EGP ; key:^s ; wait:500 ; key:^s ; wait:1200 |
| 08_WHICH_WEEK_C8 | 204.6 | termfocus ; wait:500 ; psql -d delivery -f week.sql |
| 10_AGE_OF_DATA_C10 | 223.816 | termfocus ; wait:500 ; psql -d delivery -v now='2026-12-19 09:00' -f fresh.sql |
| 11_WRITE_SHAPE_C11 | 264.777 | wait:600 ; open:spec.md ; key:^{END} ; typeat:- grain: one branch in one week ; typeat:- key: week_start branch ; typeat:- week: starts on Saturday ; typeat:- ready_by: Saturday 09:00 ; typeat:- max_age_hours: 9 ; key:^s ; wait:500 ; key:^s ; wait:1200 ; termfocus ; wait:500 ; git commit -m "Write the page of the weekly sales" |
| 14_REAL_TIME_C14 | 339.831 | wait:600 ; open:refunds.md ; typeat:- ready_by: day 1 10:00 ; typeat:- max_age_hours: 10 ; key:^s ; wait:500 ; key:^s ; wait:1200 ; termfocus ; wait:500 ; python ../check_spec.py --part 1 ; git commit -m "Say the day and the hour" ; python ../check_spec.py --part 1 |
| 01_THREE_NUMBERS_C1 | 444.266 | termfocus ; wait:500 ; source ../../17/shop-db/pg.env ; psql -d delivery -f sales.sql ; cat spec.md |
