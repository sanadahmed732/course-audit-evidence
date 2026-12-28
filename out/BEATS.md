| beat | starts at (s) | lines |
|---|---|---|
| P02_MAKE_PROJECT | 8.367 | termfocus ; cd /c/course @708 ; mkdir 06 @708 ; cd 06 @708 ; cp ../start_orders.py start_orders.py @708 ; cp ../check_lists.py check_lists.py @708 ; python start_orders.py @708 ; cd shop-orders @708 ; ls @708 |
| P03_FIRST_LIST | 75.078 | termfocus ; code . @2431 |
| P03_FIRST_LIST_B | 91.121 | key:^n ; wait:700 ; save:scripts/day.py ; wait:1500 ; typeat:quantities = [10, 9, 4, 14] ; key:{ENTER} ; wait:250 ; typeat:print(quantities) ; key:{ENTER} ; wait:250 ; typeat:print(len(quantities)) ; key:{ENTER} ; wait:250 ; key:^s ; wait:900 ; wait:150 ; key:{HOME} ; wait:150 ; termfocus ; wait:500 ; python scripts/day.py @2431 |
| P05_BY_NUMBER_1 | 180.554 | key:^{END} ; wait:300 ; key:{ENTER} ; wait:300 ; typeat:print(quantities[0]) ; wait:250 ; key:^s ; wait:900 ; wait:150 ; key:{HOME} ; wait:150 ; termfocus ; wait:500 ; python scripts/day.py @600 |
