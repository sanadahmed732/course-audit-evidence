| beat | starts at (s) | lines |
|---|---|---|
| L5-STAGE0 | 7.056 | printf 'print(11 + 4, 11 - 4, 11 * 4)\nprint(11 / 4)\nprint(11 // 4, 11 % 4)\nprint(5 ** 2)\nprint(2 + 3 * 4, (2 + 3) * 4)\n' > scripts/calc.py @600 ; touch scripts/receipt.py @600 |
| L5-13 | 20.911 | open:C:/course/05/shop-tools/scripts/receipt.py ; wait:2000 ; type:price = input("Price: ")
 ; type:quantity = input("Quantity: ")
 ; type:print(price * quantity)
 ; key:^s ; wait:1500 ; python scripts/receipt.py @1500 ; 45.5 @1500 ; 3 @4000 |
| L5-14 | 79.744 | open:C:/course/05/shop-tools/scripts/calc.py ; wait:1800 ; key:^g ; type:9999 ; key:{ENTER} ; type:print("3" + "4")
 ; type:print(3 + 4)
 ; key:^s ; wait:1200 ; python scripts/calc.py @4000 |
| L5-15 | 134.116 | open:C:/course/05/shop-tools/scripts/receipt.py ; wait:2000 ; type:price = float(input("Price: "))
 ; type:quantity = int(input("Quantity: "))
 ; type:total = price * quantity
 ; type:print(total)
 ; key:^s ; wait:1500 ; python scripts/receipt.py @1500 ; 45.5 @1500 ; 3 @3000 |
| L5-17 | 195.343 | python scripts/receipt.py @1500 ; 45.5 @1500 ; 2.5 @4000 |
| L5-18a | 212.654 | python scripts/receipt.py @1500 ; 0.1 @1500 ; 3 @3000 |
| L5-18b | 228.895 | open:C:/course/05/shop-tools/scripts/receipt.py ; wait:1800 ; key:^g ; type:4 ; key:{ENTER} ; key:{HOME} ; key:+{END} ; type:print(f"Total : {total:.2f}") ; key:^s ; wait:900 ; key:^g ; type:1 ; key:{ENTER} ; key:{HOME} ; type:# Receipt for one order. Screen output is ASCII only. ; key:{ENTER} ; key:^s ; wait:1200 ; python scripts/receipt.py @1500 ; 0.1 @1500 ; 3 @3000 |
| L5-23S | 300.997 | printf 'pieces = int(input("Pieces: "))\nsize = int(input("Box size: "))\nprint(f"Boxes : {pieces / size}")\nprint(f"Left : {pieces % size}")\n' > scripts/boxes.py @600 |
| L5-23 | 312.015 | cat scripts/boxes.py @4000 ; python ../check_part_one.py @4000 |
| L5-23b | 328.846 | open:C:/course/05/shop-tools/scripts/boxes.py ; wait:1800 ; key:^g ; type:3 ; key:{ENTER} ; key:{HOME} ; key:+{END} ; type:print(f"Boxes : {pieces // size}") ; key:^s ; wait:1200 ; python ../check_part_one.py @3000 |
| L5-25S | 382.647 | printf 'price = float(input("Price: "))\npercent = float(input("Percent: "))\nsave = price * percent / 100\nprint(f"You save : {save:.2f}")\nprint(f"You pay : {price - save:.2f}")\n' > scripts/discount.py @600 |
| L5-25 | 394.988 | cat scripts/discount.py @4000 ; python ../check_part_one.py @4000 |
| L5-01 | 411.884 | python scripts/receipt.py @1500 ; 45.5 @1500 ; 3 @4000 |
