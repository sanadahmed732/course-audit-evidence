class Source:
    pass
orders = Source()
returns = Source()
orders.name = "orders"
returns.name = "returns"
print(orders.name, returns.name)
print(orders is returns)
