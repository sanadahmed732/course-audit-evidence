from meter import measure
from readers import read_all, read_lines
print("List      :", measure(read_all, "data/big_orders.csv"))
print("Generator :", measure(read_lines, "data/big_orders.csv"))
