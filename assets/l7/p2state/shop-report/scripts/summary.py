def sum_up(quantities):
    return len(quantities), sum(quantities)
orders, units = sum_up([10, 9, 4])
print(orders, units)
print(sum_up([7, 19]))
