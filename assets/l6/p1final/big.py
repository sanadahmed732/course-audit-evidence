quantities = [10, 9, 4, 14, 7, 19]
big = []
for quantity in quantities:
    if quantity >= 10:
        big.append(quantity)
print(big)
short = [quantity for quantity in quantities if quantity >= 10]
print(short)
print([quantity * 2 for quantity in quantities])
