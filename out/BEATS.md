| beat | starts at (s) | lines |
|---|---|---|
| P2-CLEAN | 7.814 | rm -rf /c/Users/runneradmin/.vscode/extensions/github.copilot-* /c/Users/runneradmin/.vscode/extensions/github.copilot-chat-* @400 ; mkdir -p /c/Users/runneradmin/AppData/Roaming/Code/User @300 ; cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/settings.json /c/Users/runneradmin/AppData/Roaming/Code/User/settings.json @400 ; cd /c/course @300 ; rm -rf 05/shop-tools @500 ; mkdir -p /c/course/05 @300 ; cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5/start_practice.py /c/course/05/start_practice.py @600 ; ls @800 |
| P2-CD1 | 48.828 | cd /c/course/05 @300 |
| P2-PROJECT | 56.946 | python start_practice.py @3000 ; mkdir -p /c/course/05/shop-tools @200 ; ls @1000 |
| P2-SEED | 98.06 | cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/day_total_start.py /c/course/05/shop-tools/scripts/day_total.py @400 ; ls scripts @500 |
| P2-PART2 | 112.976 | cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/start_part_two.py /c/course/05/start_part_two.py @600 ; python start_part_two.py @2500 ; ls shop-tools @800 |
| P2-SEED2 | 133.398 | touch /c/course/05/shop-tools/scripts/size.py /c/course/05/shop-tools/scripts/compare.py /c/course/05/shop-tools/scripts/ship.py /c/course/05/shop-tools/scripts/loop.py /c/course/05/shop-tools/scripts/total.py /c/course/05/shop-tools/scripts/truth.py /c/course/05/shop-tools/scripts/delivery.py /c/course/05/shop-tools/scripts/big_orders.py /c/course/05/shop-tools/data/quantities.txt  /c/course/05/shop-tools/../check_part_two.py @400 ; cd /c/course/05/shop-tools @300 ; ls scripts @600 |
| P2-CD2 | 169.419 | cd /c/course/05/shop-tools @300 |
| P2-FILESEED | 178.199 | cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/size_start.py /c/course/05/shop-tools/scripts/size.py @500 ; cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/day_total_start.py /c/course/05/shop-tools/scripts/day_total.py @500 ; sha256sum /c/course/05/shop-tools/scripts/size.py /c/course/05/shop-tools/scripts/day_total.py @1200 ; cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/ship_start.py /c/course/05/shop-tools/scripts/ship.py @400 ; cp /d/a/course-audit-evidence/course-audit-evidence/assets/l5p2/day_total_start.py /c/course/05/shop-tools/scripts/day_total.py @400 |
| P2-CLEAR | 215.432 | clear @1500 |
| 5-P07_THREE_WAYS_B | 224.386 | python scripts/size.py @2000 ; 10 @2000 ; python scripts/size.py @2000 ; 9 @2000 ; python scripts/size.py @2000 ; 4 @2000 |
| 5-P09_ADD_TO_THE_BILL_B | 256.682 | python scripts/ship.py @2000 ; no @2000 ; yes @2000 ; python scripts/ship.py @2000 ; yes @2000 ; yes @2000 |
| 5-P16_COUNT_AND_TOTAL_B | 300.688 | key:{ENTER} ; python scripts/day_total.py @2000 ; 4 @2000 ; 10 @2000 ; 6 @2000 ; @2500 |
| 5-P22_ASK_FIRST_B | 438.064 | key:{ENTER} ; key:{ENTER} ; python scripts/day_total.py @2000 ; python scripts/day_total.py @2000 ; 4 @2000 ; 10 @2000 ; @2500 |
| 5-P28_CHECK_READY_B | 475.733 | python ../check_part_two.py @2000 |
