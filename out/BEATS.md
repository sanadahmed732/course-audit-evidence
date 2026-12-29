| beat | starts at (s) | lines |
|---|---|---|
| 02_MAKE_PROJECT_C2 | 7.637 | termfocus ; wait:500 ; cd /c/course ; mkdir -p 12 ; cd 12 ; python /c/course/12/start_tool.py ; cd shop-report ; ls |
| 03_MISSING_C3 | 71.691 | termfocus ; wait:500 ; code /c/course/12/shop-report ; python /c/course/12/shop-report/report.py |
| 04_DEPENDENCY_C4 | 148.098 | wait:500 |
| 05_MAKE_VENV_C5 | 149.807 | termfocus ; wait:500 ; python -m venv .venv ; ls -A ; source .venv/Scripts/activate ; which python |
| 06_VIRTUAL_ENVIRONMENT_C6 | 264.224 | wait:500 |
| 07_INSTALL_C7 | 265.931 | termfocus ; wait:500 ; python -m pip install prettytable ; python /c/course/12/shop-report/report.py |
| 08_PIP_C8 | 345.543 | wait:500 |
| 09_TWO_DOORS_C9 | 347.25 | termfocus ; wait:500 ; deactivate ; python /c/course/12/shop-report/report.py ; source .venv/Scripts/activate ; python /c/course/12/shop-report/report.py |
| 10_RANGE_MOVES_C10 | 477.212 | wait:600 ; open:C:/course/12/shop-report/needs.txt ; wait:1500 ; key:^{END} ; key:{ENTER} ; typeat:prettytable>=3.0 ; wait:500 ; key:^s ; wait:1200 ; termfocus ; wait:500 ; python -m pip install --dry-run --ignore-installed --uploaded-prior-to 2024-01-01 -r /c/course/12/stock-alert/needs.txt |
| 11_PIN_OR_RANGE_C11 | 616.275 | wait:500 |
| 12_FREEZE_C12 | 617.994 | termfocus ; wait:500 ; python -m pip freeze > /c/course/12/shop-report/requirements.txt ; cat /c/course/12/shop-report/requirements.txt |
| 13_REQUIREMENTS_C13 | 686.55 | wait:500 |
| 14_UV_MAKE_C14 | 688.278 | termfocus ; wait:500 ; deactivate ; python -m pip install uv ; python -m uv venv --python 3.14.11 fresh |
| 15_UV_FILL_C15 | 803.601 | termfocus ; wait:500 ; python -m uv pip install --python fresh -r /c/course/12/shop-report/requirements.txt ; fresh/Scripts/python report.py |
| 16_UV_C16 | 913.077 | wait:500 |
| 17_WHEN_IT_STOPS_C17 | 914.782 | wait:500 |
| 18_YOUR_TURN_ENV_C18 | 916.502 | wait:500 |
| 19_CHECK_ENV_C19 | 924.961 | termfocus ; wait:500 ; cat /c/course/12/shop-report/requirements.txt ; python /c/course/12/check_env.py ; .venv/Scripts/python.exe -m pip freeze > requirements.txt ; python /c/course/12/check_env.py |
| 20_YOU_CAN_C20 | 1043.598 | wait:500 |
| 21_NEXT_PART_C21 | 1045.311 | wait:500 |
| 01_OPEN_TWICE_C1 | 1047.029 | termfocus ; wait:500 ; python /c/course/12/shop-report/report.py ; source .venv/Scripts/activate ; python /c/course/12/shop-report/report.py |
