| beat | starts at (s) | lines |
|---|---|---|
| P02_MAKE_PROJECT | 8.015 | termfocus ; cd /c/course @3500 ; mkdir 10 @3500 ; cd 10 @3500 ; cp ../start_sources.py start_sources.py @3500 ; cp ../check_shelf.py check_shelf.py @3500 ; python start_sources.py @3500 ; cd shop-day @3500 ; ls @3500 |
| P04_FIRST_CLASS | 72.516 | termfocus ; code . @3500 |
| P04_FIRST_CLASS_B | 85.277 | fitcode ; wait:900 ; key:^n ; wait:700 ; save:scripts/first.py ; wait:1600 ; typeat:class Source: ; key:{ENTER} ; wait:250 ; typeat:    pass ; key:{ENTER} ; wait:250 ; typeat:orders = Source() ; key:{ENTER} ; wait:250 ; typeat:returns = Source() ; key:{ENTER} ; wait:250 ; typeat:orders.name = "orders" ; key:{ENTER} ; wait:250 ; typeat:returns.name = "returns" ; key:{ENTER} ; wait:250 ; typeat:print(orders.name, returns.name) ; key:{ENTER} ; wait:250 ; typeat:print(orders is returns) ; key:{ENTER} ; wait:250 ; key:^s ; wait:1200 ; key:{HOME} ; wait:150 ; termfocus ; wait:500 ; python scripts/first.py @3500 |
