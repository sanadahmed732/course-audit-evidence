import csv
from readers import read_lines
def only(rows, product):
    for row in rows:
        if row["product"] == product:
            yield row
rows = csv.DictReader(read_lines("data/big_orders.csv"))
tea = only(rows, "Tea 250 g")
print("Tea units :", sum(int(row["quantity"]) for row in tea))
