| beat | starts at (s) | lines |
|---|---|---|
| L5V-PREP | 7.103 | cd /c/course @400 ; rm -rf 05/shop-tools @600 ; mkdir -p /c/course/01-foundations @400 ; cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5/start_practice.py /c/course/start_practice.py ; cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5/check_part_one.py /c/course/check_part_one.py ; ls @1500 |
| L5V-STAGE1 | 37.669 | cd /c/course/05 @400 ; mkdir -p shop-tools shop-tools/scripts @400 ; cd shop-tools @400 ; touch scripts/values.py scripts/calc.py scripts/receipt.py @600 ; touch /c/course/05/shop-tools/../check_part_one.py @400 ; printf 'pieces = int(input("Pieces: "))\nsize = int(input("Box size: "))\nprint(f"Boxes : {pieces / size}")\nprint(f"Left : {pieces %% size}")\n' > scripts/boxes.py @800 ; printf 'price = float(input("Price: "))\npercent = float(input("Percent: "))\nsave = price * percent / 100\nprint(f"You save : {save:.2f}")\nprint(f"You pay : {price - save:.2f}")\n' > scripts/discount.py @800 |
| L5P2-CD1 | 79.353 | cd /c/course/05 @300 |
| L5P2-STAGE | 88.227 | mkdir -p /c/course/05 /c/course/05/shop-tools /c/course/05/shop-tools/scripts @300 ; touch /c/course/05/start_part_two.py @200 ; cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/start_part_two.py /c/course/05/start_part_two.py @600 ; python start_part_two.py @2500 ; touch /c/course/05/check_part_two.py /c/course/05/shop-tools/delivery.py /c/course/05/shop-tools/big_orders.py @200 ; ls @1000 |
| L5P2-CD2 | 122.937 | cd /c/course/05/shop-tools @300 |
| L5P2-TOUCH | 132.202 | touch ../check_part_two.py @200 |
| 5-P28_CHECK_READY_B | 141.342 | python ../check_part_two.py @2000 |
