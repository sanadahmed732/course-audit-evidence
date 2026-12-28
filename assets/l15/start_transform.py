# Makes the two practice projects for lecture fifteen. All data is made up.
# Screen output is ASCII only.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

NEEDS = "pandas>=3.1,<4\n"

NOVEMBER = """order,day,city,amount
1901,04/11/2026,Cairo,250
1902,10/11/2026,Tanta,180
1903,15/11/2026,Cairo,90
1904,21/11/2026,Mansoura,60
1905,28/11/2026,Tanta,220
"""

DECEMBER = """order,day,city,amount
2001,01/12/2026,Tanta,300
2002,01/12/2026,Zifta,120
2003,03/12/2026,Cairo,500
2004,05/12/2026,Tanta,200
2005,08/12/2026,Mansoura,150
2006,09/12/2026,Cairo,100
2007,12/12/2026,Tanta,130
"""

CITIES = """city,region
Tanta,Delta
Zifta,Delta
Cairo,Capital
Aswan,South
"""

CITIES_NEW = """city,region
Tanta,Delta
Zifta,Delta
Cairo,Capital
Tanta,Delta
Aswan,South
"""

LAST_REPORT = """city,orders,total,average
Cairo,2,600,300
Mansoura,1,150,150
Tanta,3,630,210
Zifta,1,120,120
All,7,1500,214.29
"""

MAKE_BIG = '''# Makes data/big.csv: one million made-up orders, about 45 MB. Screen output is ASCII only.
import random

CITIES = ["Tanta", "Zifta", "Cairo", "Mansoura"]
ROWS = 1_000_000

random.seed(15)
total = 0
with open("data/big.csv", "w", encoding="ascii", newline="\\n") as file:
    file.write("order,day,city,note,amount\\n")
    for number in range(1, ROWS + 1):
        amount = random.randint(20, 500)
        total += amount
        day = random.randint(1, 30)
        file.write(f"{number},{day:02d}/11/2026,{random.choice(CITIES)},paid at the shop,{amount}\\n")
print("Rows  :", ROWS)
print("Total :", total)
'''

OCTOBER_SALES = """sale,day,branch,amount
501,03/10/2026,Tanta One,400
502,07/10/2026,Zifta,250
503,12/10/2026,Online,90
504,21/10/2026,Cairo West,700
"""

NOVEMBER_SALES = """sale,day,branch,amount
505,02/11/2026,Tanta One,350
506,05/11/2026,Cairo West,600
507,11/11/2026,Zifta,120
508,19/11/2026,Online,80.5
"""

BRANCHES = """branch,region
Tanta One,Delta
Zifta,Delta
Cairo West,Capital
Zifta,Delta
Luxor,South
"""

IGNORE = """.venv/
__pycache__/
data/big.csv
"""

TASK = """# Branch report: the task

Set up the environment first, as in lecture twelve. needs.txt is here.

The sales files have the columns sale, day, branch, amount. The branch list has branch, region.
The branch list may hold the same row twice. A sale may have a branch that is not in the list.

Part one: regions.py has two functions. Each takes two paths, like data/sales_october.csv and data/branches.csv
- joined(sales, branches) returns every sale with its region. Every sale is there once.
  A sale whose branch is not in the list stays, and its region is missing.
- by_region(sales, branches) returns one row for each region, with three columns: region, sales, total.
  sales is how many sales, and total is the sum of amount. A sale with no region counts under No region.

Part two: report.py has one function, report(files, branches, target)
- files is a list of paths of sales files. It reads all of them, and the branch list.
- day is written day/month/year. 05/11/2026 is the fifth of November.
- It writes the report to the file target, with the columns month, region, sales, total.
- month is the year and the month, like 2026-11. One row for each month and region.
- The rows are sorted by month, then by region.
- Every sale counts once. A sale with no region counts under No region.
- No total row: who adds up the column total gets the total of the sales files.
- The files it reads do not change.
"""

projects = {
    "city-sales/needs.txt": NEEDS,
    "city-sales/.gitignore": IGNORE,
    "city-sales/make_big.py": MAKE_BIG,
    "city-sales/data/november.csv": NOVEMBER,
    "city-sales/data/december.csv": DECEMBER,
    "city-sales/data/cities.csv": CITIES,
    "city-sales/data/cities_new.csv": CITIES_NEW,
    "city-sales/data/last_report.csv": LAST_REPORT,
    "branch-report/needs.txt": NEEDS,
    "branch-report/.gitignore": IGNORE,
    "branch-report/data/sales_october.csv": OCTOBER_SALES,
    "branch-report/data/sales_november.csv": NOVEMBER_SALES,
    "branch-report/data/branches.csv": BRANCHES,
    "branch-report/TASK.md": TASK,
}

for name in ("city-sales", "branch-report"):
    if (HERE / name).exists():
        print(f"STOPPED: {name} is already here. Nothing was changed.")
        sys.exit(1)

for name, text in projects.items():
    path = HERE / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")

print("Made : city-sales, branch-report")
print("Data : made up")