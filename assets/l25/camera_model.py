# FOR THE RECORDING ONLY. Do not give this file to learners.
# Puts answers in shop-model, with one mistake that is there on purpose.
#   python ../camera_model.py 1   for cue 20
#   python ../camera_model.py 2   for cue 25-P17
# Screen output is ASCII only.
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "shop-model"

files = {
    "1": {
        "erd.md": r"""# The branch of Tanta

```mermaid
erDiagram
    customers ||--o{ orders : places
    orders ||--|{ lines : holds
    products ||--o{ lines : "is in"
    orders ||--o| payments : "is paid by"
    drivers |o--o{ orders : takes
    suppliers ||--|{ supplies : sells
    products ||--o{ supplies : "comes from"
    customers {
        int customer_id PK
        text card UK
        text name
        text phone
    }
    orders {
        int order_id PK
        int customer_id FK
        int driver_id FK
        int payment_id FK
        date ordered_on
    }
    products {
        int product_id PK
        text name UK
        text unit
    }
    lines {
        int order_id PK, FK
        int product_id PK, FK
        int quantity
        numeric price
    }
    payments {
        int payment_id PK
        date paid_on
        numeric amount
    }
    drivers {
        int driver_id PK
        text name
        text phone
    }
    suppliers {
        int supplier_id PK
        text name
        text phone
    }
    supplies {
        int supplier_id PK, FK
        int product_id PK, FK
        numeric cost
    }
```
""",
    },
    "2": {
        "buying/tables.sql": r"""DROP SCHEMA IF EXISTS buying CASCADE;
CREATE SCHEMA buying;
CREATE TABLE buying.suppliers (
    code text PRIMARY KEY,
    supplier text NOT NULL,
    phone text NOT NULL
);
CREATE TABLE buying.items (
    item text PRIMARY KEY,
    unit text NOT NULL
);
CREATE TABLE buying.buys (
    buy_id integer PRIMARY KEY,
    bought_on date NOT NULL,
    code text NOT NULL REFERENCES buying.suppliers,
    phone text NOT NULL
);
CREATE TABLE buying.buy_lines (
    buy_id integer REFERENCES buying.buys,
    item text REFERENCES buying.items,
    quantity integer NOT NULL,
    cost numeric(10,2) NOT NULL,
    PRIMARY KEY (buy_id, item)
);
""",
        "buying/fill.sql": r"""BEGIN;
TRUNCATE buying.suppliers, buying.items, buying.buys, buying.buy_lines;
INSERT INTO buying.suppliers (code, supplier, phone)
SELECT DISTINCT ON (code) code, supplier, phone FROM old.buying ORDER BY code, bought_on DESC;
INSERT INTO buying.items (item, unit)
SELECT item_1, unit_1 FROM old.buying
UNION
SELECT item_2, unit_2 FROM old.buying WHERE item_2 IS NOT NULL;
INSERT INTO buying.buys (buy_id, bought_on, code, phone)
SELECT buy_id, bought_on, code, phone FROM old.buying;
INSERT INTO buying.buy_lines (buy_id, item, quantity, cost)
SELECT buy_id, item_1, qty_1, cost_1 FROM old.buying
UNION ALL
SELECT buy_id, item_2, qty_2, cost_2 FROM old.buying WHERE item_2 IS NOT NULL;
COMMIT;
""",
    },
}

if len(sys.argv) != 2 or sys.argv[1] not in files:
    print("STOPPED: type 1 or 2 after the name of this file.")
    sys.exit(1)
if not PROJECT.is_dir():
    print("STOPPED: there is no shop-model here.")
    sys.exit(1)
for name, text in files[sys.argv[1]].items():
    (PROJECT / name).write_text(text, encoding="ascii", newline="\n")
if sys.argv[1] == "2":
    for command in (["git", "add", "."], ["git", "commit", "-m", "Answer part two"]):
        done = subprocess.run(command, cwd=PROJECT, capture_output=True, encoding="utf-8", errors="replace")
        if done.returncode:
            print("STOPPED: " + ascii((done.stderr or done.stdout).strip()))
            sys.exit(1)
print("Ready to record")
