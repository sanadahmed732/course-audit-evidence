def count_big(quantities, limit=10):
    big = 0
    for quantity in quantities:
        if quantity >= limit:
            big += 1
    return big
