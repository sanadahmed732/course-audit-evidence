import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE / "shop-orders"
SCRIPTS = PROJECT / "scripts"
SCRIPTS.mkdir(parents=True, exist_ok=True)

FILES = {
    "names.py": 'products = ["Rice 5 kg", "Tea 250 g", "Oil 1 L", "Rice 5 kg", "Tea 250 g"]\n',
    "unpaid.py": "unpaid = set()\n",
    "steps.py": 'numbers = list(range(1, 200001))\nwanted = int(input("Find: "))\n',
    "count.py": 'while True:\n    text = input()\n    if not text:\n        break\n'
                '    product, quantity = text.split(",")\n',
    "group.py": "groups = {}\nwhile True:\n    text = input()\n    if not text:\n        break\n",
}

for name, body in FILES.items():
    (SCRIPTS / name).write_text(body, encoding="utf-8")

for helper in ("race.py", "check_lookups.py"):
    source = HERE / helper
    if source.exists():
        shutil.copyfile(source, HERE / "06" / helper)

print("Made : report scripts")
print("Files : " + ", ".join(sorted(FILES)))
