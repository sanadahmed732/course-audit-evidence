| beat | starts at (s) | lines |
|---|---|---|
| 01_FOUR_KINDS_C1 | 8.252 | termfocus ; wait:500 ; cat loads.csv ; python load.py |
| 03_MAKE_PROJECT_C3 | 51.737 | termfocus ; wait:500 ; python start_inbox.py ; cd shop-inbox ; head -n 7 TASK.md |
| 05_FIRST_DAY_C5 | 88.284 | termfocus ; wait:500 ; python arrive.py 14 ; python peek.py tanta 14 |
| 07_WHICH_LETTERS_C7 | 109.196 | termfocus ; wait:500 ; python guess.py tanta 14 ; cat sources.csv |
| 08_FOUR_READERS_C8 | 141.594 | wait:600 ; open:readers.py ; wait:1500 ; key:^{END} ; key:Enter ; typeat:return read_table(path).to_pylist() ; wait:500 ; key:^s ; wait:1200 ; termfocus ; wait:500 ; python shapes.py |
| 09_SECOND_DAY_C9 | 209.195 | termfocus ; wait:500 ; python arrive.py 15 |
| 12_STRANGE_FILES_C12 | 250.385 | wait:600 ; open:find.py ; wait:1500 ; key:^{END} ; key:Enter ; typeat:return path.suffix == agreed ; wait:500 ; key:^s ; wait:1200 ; termfocus ; wait:500 ; python find.py |
| 13_FIRST_LOAD_C13 | 312.854 | wait:600 ; open:load.py ; wait:1500 ; key:^{END} ; key:Enter ; typeat:save_clean(path, rows) ; key:Enter ; typeat:write_log(path, rows) ; wait:500 ; key:^s ; wait:1200 ; termfocus ; wait:500 ; python load.py |
| 14_REMEMBER_IT_C14 | 371.614 | wait:600 ; open:find.py ; wait:1500 ; key:^g ; key:30 ; key:Enter ; key:{HOME} ; key:+{END} ; typeat:done = loaded() ; wait:500 ; key:^s ; wait:1200 ; termfocus ; wait:500 ; python load.py |
| 16_HALF_A_FILE_C16 | 422.447 | wait:600 ; open:stock.py ; wait:1500 ; select:, ".part" and press Delete ; key:Delete ; wait:500 ; key:^s ; wait:1200 ; termfocus ; wait:500 ; python ../check_inbox.py 1 ; git add . ; git commit -m "Skip part files" ; !py |
