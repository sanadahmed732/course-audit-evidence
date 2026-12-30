| beat | starts at (s) | lines |
|---|---|---|
| 02_MAKE_PROJECT_C2 | 7.987 | termfocus ; wait:500 ; cd /c/course ; mkdir -p 12 ; cd 12 ; python /c/course/12/start_tool.py ; cd shop-report ; ls |
| 03_MISSING_C3 | 69.854 | termfocus ; wait:500 ; code /c/course/12/shop-report ; python /c/course/12/shop-report/report.py |
| 04_DEPENDENCY_C4 | 116.133 | wait:500 |
| 05_MAKE_VENV_C5 | 117.852 | termfocus ; wait:500 ; python -m venv .venv ; ls -A ; source .venv/Scripts/activate ; which python |
| 06_VIRTUAL_ENVIRONMENT_C6 | 182.435 | wait:500 |
| 07_INSTALL_C7 | 184.145 | termfocus ; wait:500 ; python -m pip install prettytable ; python /c/course/12/shop-report/report.py |
| 08_PIP_C8 | 232.456 | wait:500 |
| 09_TWO_DOORS_C9 | 234.173 | termfocus ; wait:500 ; deactivate ; python /c/course/12/shop-report/report.py ; source .venv/Scripts/activate ; python /c/course/12/shop-report/report.py |
| 10_RANGE_MOVES_C10 | 296.628 | wait:600 ; open:C:/course/12/shop-report/needs.txt ; wait:1500 ; key:^{END} ; key:{ENTER} ; typeat:prettytable>=3.0 ; wait:500 ; key:^s ; wait:1200 ; termfocus ; wait:500 ; python -m pip install --dry-run --ignore-installed --uploaded-prior-to 2024-01-01 -r /c/course/12/stock-alert/needs.txt |
| 11_PIN_OR_RANGE_C11 | 380.924 | wait:500 |
| 12_FREEZE_C12 | 382.638 | termfocus ; wait:500 ; python -m pip freeze > /c/course/12/shop-report/requirements.txt ; cat /c/course/12/shop-report/requirements.txt |
| 13_REQUIREMENTS_C13 | 425.14 | wait:500 |
| 14_UV_MAKE_C14 | 426.852 | termfocus ; wait:500 ; deactivate ; python -m pip install uv ; python -m uv venv --python 3.14.11 fresh |
| 15_UV_FILL_C15 | 485.254 | termfocus ; wait:500 ; python -m uv pip install --python fresh -r /c/course/12/shop-report/requirements.txt ; fresh/Scripts/python report.py |
| 16_UV_C16 | 538.414 | wait:500 |
| 17_WHEN_IT_STOPS_C17 | 540.126 | wait:500 |
| 18_YOUR_TURN_ENV_C18 | 541.837 | wait:500 |
| 19_CHECK_ENV_C19 | 556.797 | termfocus ; wait:500 ; cat /c/course/12/shop-report/requirements.txt ; python /c/course/12/check_env.py ; .venv/Scripts/python.exe -m pip freeze > requirements.txt ; python /c/course/12/check_env.py |
| 20_YOU_CAN_C20 | 612.24 | wait:500 |
| 21_NEXT_PART_C21 | 613.955 | wait:500 |
| 01_OPEN_TWICE_C1 | 615.676 | termfocus ; wait:500 ; python /c/course/12/shop-report/report.py ; source .venv/Scripts/activate ; python /c/course/12/shop-report/report.py |
