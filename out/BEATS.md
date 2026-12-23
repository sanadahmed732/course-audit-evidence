| beat | starts at (s) | lines |
|---|---|---|
| L5-03 | 7.058 | cd /c/course @1200 ; python --version @3000 |
| L5-04 | 19.501 | mkdir 05 @1200 ; cd 05 @1200 ; cp /c/course/start_practice.py /c/course/check_part_one.py . @1500 ; python start_practice.py @2500 ; cd shop-tools @1200 ; ls @2000 |
| L5-05a | 48.048 | open:C:/course/05/shop-tools ; newfile ; type:price = 45.5
 ; type:print(price)
 ; save:C:/course/05/shop-tools/scripts/values.py ; wait:2000 ; python scripts/values.py @2500 |
| L5-05b | 117.557 | open:C:/course/05/shop-tools/scripts/values.py ; wait:1500 ; key:^g ; type:1 ; key:{ENTER} ; key:{HOME} ; key:+{END} ; type:price = 50 ; key:^s ; wait:1500 ; python scripts/values.py @2500 |
| L5-08a | 170.482 | open:C:/course/05/shop-tools/scripts/values.py ; wait:1500 ; key:^g ; type:2 ; key:{ENTER} ; key:{HOME} ; key:+{END} ; type:print(Price) ; key:^s ; wait:1500 ; python scripts/values.py @4000 |
| L5-08b | 224.865 | open:C:/course/05/shop-tools/scripts/values.py ; wait:1500 ; key:^g ; type:2 ; key:{ENTER} ; key:{HOME} ; key:+{END} ; type:print(price) ; key:^s ; wait:1500 ; python scripts/values.py @2500 |
| L5-09 | 277.759 | open:C:/course/05/shop-tools/scripts/values.py ; wait:1500 ; key:^g ; type:9999 ; key:{ENTER} ; key:^s ; wait:800 ; type:product = "Tea 250 g"
 ; type:quantity = 3
 ; type:paid = True
 ; type:print(type(product), type(quantity))
 ; type:print(type(price), type(paid))
 ; key:^s ; wait:1500 ; open:C:/course/05/shop-tools/scripts/values.py ; wait:1500 ; key:^g ; type:1 ; key:{ENTER} ; key:{HOME} ; key:+{END} ; type:price = 45.5 ; key:^s ; wait:1500 ; python scripts/values.py @4000 |
| L5-11 | 385.325 | open:C:/course/05/shop-tools ; newfile ; type:print(11 + 4, 11 - 4, 11 * 4)
 ; type:print(11 / 4)
 ; type:print(11 // 4, 11 % 4)
 ; type:print(5 ** 2)
 ; type:print(2 + 3 * 4, (2 + 3) * 4)
 ; save:C:/course/05/shop-tools/scripts/calc.py ; wait:2000 ; python scripts/calc.py @4000 |
