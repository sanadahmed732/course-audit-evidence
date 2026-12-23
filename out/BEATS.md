| beat | starts at (s) | lines |
|---|---|---|
| L5-03 | 7.049 | cd /c/course @1200 ; python --version @3000 |
| L5-04 | 19.493 | mkdir 05 @1200 ; cd 05 @1200 ; cp /c/course/start_practice.py /c/course/check_part_one.py . @1500 ; python start_practice.py @2500 ; cd shop-tools @1200 ; ls @2000 |
| L5-STAGE1 | 48.021 | touch scripts/values.py scripts/calc.py @800 |
| L5-05a | 55.351 | open:C:/course/05/shop-tools/scripts/values.py ; wait:2000 ; type:price = 45.5
 ; type:print(price)
 ; key:^s ; wait:1500 ; python scripts/values.py @2500 |
| L5-05b | 102.792 | open:C:/course/05/shop-tools/scripts/values.py ; wait:1800 ; key:^g ; type:1 ; key:{ENTER} ; key:{HOME} ; key:+{END} ; type:price = 50 ; key:^s ; wait:1500 ; python scripts/values.py @2500 |
| L5-08a | 155.875 | open:C:/course/05/shop-tools/scripts/values.py ; wait:1800 ; key:^g ; type:2 ; key:{ENTER} ; key:{HOME} ; key:+{END} ; type:print(Price) ; key:^s ; wait:1500 ; python scripts/values.py @4000 |
| L5-08b | 210.505 | open:C:/course/05/shop-tools/scripts/values.py ; wait:1800 ; key:^g ; type:2 ; key:{ENTER} ; key:{HOME} ; key:+{END} ; type:print(price) ; key:^s ; wait:1500 ; python scripts/values.py @2500 |
| L5-09 | 263.555 | open:C:/course/05/shop-tools/scripts/values.py ; wait:1800 ; key:^g ; type:9999 ; key:{ENTER} ; type:product = "Tea 250 g"
 ; type:quantity = 3
 ; type:paid = True
 ; type:print(type(product), type(quantity))
 ; type:print(type(price), type(paid))
 ; key:^s ; wait:1200 ; key:^g ; type:1 ; key:{ENTER} ; key:{HOME} ; key:+{END} ; type:price = 45.5 ; key:^s ; wait:1200 ; python scripts/values.py @4000 |
| L5-11 | 335.672 | open:C:/course/05/shop-tools/scripts/calc.py ; wait:2000 ; type:print(11 + 4, 11 - 4, 11 * 4)
 ; type:print(11 / 4)
 ; type:print(11 // 4, 11 % 4)
 ; type:print(5 ** 2)
 ; type:print(2 + 3 * 4, (2 + 3) * 4)
 ; key:^s ; wait:1500 ; python scripts/calc.py @4000 |
