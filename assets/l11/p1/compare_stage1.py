from meter import measure
from readers import read_all
print("List      :", measure(read_all, "data/big_orders.csv"))
