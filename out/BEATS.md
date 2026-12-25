| beat | starts at (s) | lines |
|---|---|---|
| P2-CLEAN | 7.544 | rm -rf /c/Users/runneradmin/.vscode/extensions/github.copilot-* /c/Users/runneradmin/.vscode/extensions/github.copilot-chat-* @400 ; mkdir -p /c/Users/runneradmin/AppData/Roaming/Code/User @300 ; cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/settings.json /c/Users/runneradmin/AppData/Roaming/Code/User/settings.json @400 ; cd /c/course @300 ; rm -rf 05/shop-tools @500 ; mkdir -p /c/course/05 @300 ; cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5/start_practice.py /c/course/05/start_practice.py @600 ; ls @800 ; clear @600 |
| P2-CD1 | 51.337 | cd /c/course/05 @300 ; clear @400 |
| P2-PROJECT | 62.189 | python start_practice.py @3000 ; mkdir -p /c/course/05/shop-tools @200 ; ls @1000 ; clear @600 |
| P2-FIX | 83.899 | cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/check_part_two.py /c/course/05/check_part_two.py @400 ; cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/delivery_bad.py /c/course/05/shop-tools/scripts/delivery.py @400 ; cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/big_orders_final.py /c/course/05/shop-tools/scripts/big_orders.py @400 ; touch /c/course/05/shop-tools/data/quantities.txt /c/course/05/shop-tools/../check_part_two.py @400 ; cd /c/course/05/shop-tools @300 ; ls scripts @600 ; clear @600 |
| P2-A1 | 122.748 | cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/day_total_done.py /c/course/05/shop-tools/scripts/day_total.py @400 ; cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/compare_final.py /c/course/05/shop-tools/scripts/compare.py @400 ; clear @600 |
| 5-P01_OPEN_DAY | 144.044 | cat data/quantities.txt | python scripts/day_total.py @4000 |
| 5-P05_COMPARE_B | 158.454 | clear @600 ; python scripts/compare.py @3000 |
| P2-A2 | 173.854 | cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/size_final.py /c/course/05/shop-tools/scripts/size.py @400 ; clear @600 |
| 5-P07_THREE_WAYS_B | 188.503 | python scripts/size.py @2000 ; 10 @2000 ; python scripts/size.py @2000 ; 9 @2000 ; python scripts/size.py @2000 ; 4 @2000 |
| P2-A3 | 221.908 | cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/ship_final.py /c/course/05/shop-tools/scripts/ship.py @400 ; clear @600 |
| 5-P09_ADD_TO_THE_BILL_B | 236.37 | python scripts/ship.py @2000 ; no @2000 ; yes @2000 ; python scripts/ship.py @2000 ; yes @2000 ; yes @2000 |
| P2-A4 | 269.046 | cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/day_total_11.py /c/course/05/shop-tools/scripts/day_total.py @400 ; clear @600 |
| 5-P16_COUNT_AND_TOTAL_B | 283.791 | python scripts/day_total.py @2000 ; 4 @2000 ; 10 @2000 ; 6 @2000 ; [key:ENTER] @2500 |
| P2-A5 | 311.343 | cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/day_total_done.py /c/course/05/shop-tools/scripts/day_total.py @400 ; clear @600 |
| 5-P22_ASK_FIRST_B | 326.166 | python scripts/day_total.py @2000 ; [key:ENTER] @2500 ; python scripts/day_total.py @2000 ; 4 @2000 ; 10 @2000 ; [key:ENTER] @2500 |
| 5-P26_CHECK_DELIVERY_A | 357.768 | clear @600 ; ls .. @2000 ; python ../check_part_two.py @3000 ; cat scripts/delivery.py @3000 |
| 5-P28_CHECK_READY_A | 384.547 | clear @600 ; cat scripts/big_orders.py @4000 ; cat data/quantities.txt | python scripts/big_orders.py @2000 |
| P2-DELFIX | 410.357 | cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/delivery_fixed.py /c/course/05/shop-tools/scripts/delivery.py @400 ; clear @600 |
| 5-P28_CHECK_READY_B | 425.368 | python ../check_part_two.py @2000 |
