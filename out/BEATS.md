| beat | starts at (s) | lines |
|---|---|---|
| T01_SLEEP20 | 7.752 | termfocus ; wait:500 ; python -c "import time; time.sleep(20)" |
| T02_AFTER | 28.894 | termfocus ; wait:500 ; echo clock-done |
| T03_READ_INDENT | 45.583 | termfocus ; wait:500 ; cat -A probe/indent.py |
