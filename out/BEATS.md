| beat | starts at (s) | lines |
|---|---|---|
| 5-P15_UNTIL_EMPTY_A | 7.997 | open:scripts/day_total.py ; key:^a ; type:while True:
    text = input("Quantity: ")
    if not text:
        break
    print("Got", text) ; key:^s ; termfocus |
| 5-P15_UNTIL_EMPTY_B | 57.828 | python scripts/day_total.py @2000 ; 4 @2000 ; 10 @2000 ; [key:ENTER] @2500 |
| 5-P16_COUNT_AND_TOTAL_A | 81.321 | open:scripts/day_total.py ; key:^a ; type:total = 0
count = 0
while True:
    text = input("Quantity: ")
    if not text:
        break
    quantity = int(text)
    total += quantity
    count += 1
print(f"Orders : {count}")
print(f"Units : {total}") ; key:^s ; termfocus |
| 5-P17_SKIP_ZERO | 164.037 | open:scripts/day_total.py ; key:^a ; type:total = 0
count = 0
while True:
    text = input("Quantity: ")
    if not text:
        break
    quantity = int(text)
    if quantity == 0:
        continue
    total += quantity
    count += 1
print(f"Orders : {count}")
print(f"Units : {total}") ; key:^s ; termfocus ; python scripts/day_total.py @2000 ; 4 @2000 ; 0 @2000 ; 6 @2000 ; [key:ENTER] @3000 |
| 5-P19_WHAT_IS_EMPTY_A | 276.276 | open:scripts/truth.py ; key:^a ; type:print(bool(""), bool("Tea"))
print(bool(0), bool(5))
print(bool(None))
print(bool("0")) ; key:^s ; termfocus |
| 5-P19_WHAT_IS_EMPTY_B | 328.015 | python scripts/truth.py @3000 |
| 5-P23_FROM_A_FILE | 342.138 | open:scripts/day_total.py ; key:^{g} ; type:4 ; key:{ENTER} ; key:{HOME} ; key:+{END} ; type:text = input() ; key:^s ; termfocus ; cat data/quantities.txt @2000 ; cat data/quantities.txt | python scripts/day_total.py @4000 |
| 5-P26_CHECK_DELIVERY_B | 409.757 | open:scripts/delivery.py ; key:^{g} ; type:3 ; key:{ENTER} ; key:{HOME} ; key:+{END} ; type:if pickup or total >= 500: ; key:^s ; termfocus ; python ../check_part_two.py @3000 |
