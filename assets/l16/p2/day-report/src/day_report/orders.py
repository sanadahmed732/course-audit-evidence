import csv
import logging
from pathlib import Path


def read_quantity(text, limit):
    quantity = int(text)
    if quantity < 1 or quantity > limit:
        raise ValueError(f"quantity must be 1 to {limit}, not {quantity}")
    return quantity


def read_price(text):
    price = float(text.replace(",", ""))
    if price <= 0:
        raise ValueError(f"price must be more than 0, not {price}")
    return price


class Orders:
    """One orders file. It gives the good orders, and counts the bad ones."""

    def __init__(self, path, max_quantity):
        self.path = path
        self.max_quantity = max_quantity
        self.kept = 0
        self.rejected = 0

    def read(self):
        with Path(self.path).open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                try:
                    amount = read_quantity(row["quantity"], self.max_quantity) * read_price(row["price"])
                except ValueError as error:
                    self.rejected += 1
                    logging.warning(f"Order {row['order']} rejected: {error}")
                else:
                    self.kept += 1
                    yield {"order": row["order"], "city": row["city"], "amount": amount}
