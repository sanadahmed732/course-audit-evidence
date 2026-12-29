from readers import read_lines
count = 0
for line in read_lines("data/big_orders.csv"):
    count += 1
    if line.endswith(",20"):
        break
print(line)
print("Lines read :", count)
