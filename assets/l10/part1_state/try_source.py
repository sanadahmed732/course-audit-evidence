from source import Source
orders = Source("orders", "data/orders.csv")
returns = Source("returns", "data/returns.csv", ";")
print(orders.name, len(orders.read()))
print(returns.name, len(returns.read()))
