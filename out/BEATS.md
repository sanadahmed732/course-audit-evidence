| beat | starts at (s) | lines |
|---|---|---|
| P03_WRITE | 7.933 | fitcode ; wait:1000 ; key:^n ; wait:800 ; save:scripts/read.py ; wait:2000 ; typeat:from pathlib import Path ; key:{ENTER} ; wait:300 ; typeat:path = Path("data/orders.txt") ; key:{ENTER} ; wait:300 ; typeat:lines = path.read_text(encoding="utf-8").splitlines() ; key:{ENTER} ; wait:300 ; typeat:print(len(lines), lines[0]) ; wait:400 ; key:^s ; wait:1500 ; key:{HOME} ; wait:150 ; termfocus ; wait:600 ; code . @4000 |
| P03_RUN | 92.358 | python scripts/read.py @4000 |
