class Source:
    def __init__(self, name):
        self.name = name
        self.rejected = []
orders = Source("orders")
returns = Source("returns")
orders.rejected.append("5")
print(returns.name, returns.rejected)
