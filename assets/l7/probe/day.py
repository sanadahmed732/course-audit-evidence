def read_orders():
    orders = []
    while True:
        text = input()
        if not text:
            return orders
        orders.append(text.split(","))
def count_units(orders):
    units = 0
    for product, quantity in orders:
        units += int(quantity)
    return units
def show_day(orders, units):
    print(f"Orders : {len(orders)}")
    print(f"Units : {units}")
orders = read_orders()
show_day(orders, count_units(orders))
