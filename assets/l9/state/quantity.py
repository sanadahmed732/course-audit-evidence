def read_quantity(text):
    quantity = int(text)
    if quantity < 1:
        raise ValueError(f"quantity must be 1 or more, not {quantity}")
    return quantity
print(read_quantity("3"))
print(read_quantity("0"))
