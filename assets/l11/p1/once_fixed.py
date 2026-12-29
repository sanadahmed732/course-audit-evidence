from readers import read_lines
lines = read_lines("data/orders.csv")
print(len(list(lines)))
print(len(list(read_lines("data/orders.csv"))))
