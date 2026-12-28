class Source:
    def __init__(self, name):
        self.name = name
        self._skipped = 0
    def skip(self):
        self._skipped += 1
    @property
    def skipped(self):
        return self._skipped
orders = Source("orders")
orders.skip()
print(orders.skipped)
