def show_total(price, quantity):
    print(price * quantity)
def get_total(price, quantity):
    return price * quantity
first = show_total(45.5, 2)
second = get_total(45.5, 2)
print(first, second)
print(get_total(45.5, 2) + 30)
