class Shelf:
    def __init__(self, product, quantity):
        self.product = product
        self._quantity = quantity
        self.moves = []
    @property
    def quantity(self):
        return self._quantity
    def add(self, amount):
        self._quantity += amount
        self.moves.append(amount)
    def take(self, amount):
        if amount > self._quantity:
            raise ValueError(f"only {self._quantity} left, not {amount}")
        self._quantity -= amount
        self.moves.append(-amount)
